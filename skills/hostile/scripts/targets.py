"""Where an attack pays most (F60): what bare /hostile reads before it offers its five.

  targets.py                      the files worth attacking, as JSON, the riskiest first
  targets.py --log FILE[,FILE] --angle NAME --commit REV [--found bugs=1,hypotheses=0,questions=2,tokens=90000]
                                  one line in .flow/hostile/log.jsonl: what was attacked, with what, and what came

The order: the files of `core` (flow.json) first; in each group the hotspots of the canon (changes × tokens), a file no
test reaches counting double. It opens no agent and judges no angle: that takes reading the file, and is the skill's.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import posixpath
import subprocess
import sys
from pathlib import Path

SKILLS = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(SKILLS / "flow" / "scripts"))
from plan import Project  # noqa: E402

FOUND = ("bugs", "old", "hypotheses", "questions", "tokens")


def git(root: Path, *args: str) -> str | None:
    run = subprocess.run(["git", "-C", str(root), *args], capture_output=True, encoding="utf-8", errors="replace")
    return run.stdout if run.returncode == 0 else None


def log_path(root: Path) -> Path:
    return root / ".flow" / "hostile" / "log.jsonl"


def past(root: Path) -> list[dict]:
    path = log_path(root)
    return [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines() if l.strip()] if path.is_file() else []


def changed_since(root: Path, commit: str, file: str) -> int | None:
    """The lines added and removed in the file since that commit; None when git no longer has it."""
    out = git(root, "diff", "--numstat", commit, "--", f":(literal){file}")  # a name with [ ] is no pattern
    if out is None:
        return None
    return sum(int(n) for l in out.splitlines() for n in l.split("\t")[:2] if n.isdigit())


def cost(tokens: int) -> int:
    """About what one agent spends, in thousands of tokens: opening it, and reading the file and what is around it
    (measured in research/data/2026-12-19-revisao-hostil.md; a rough figure, from few runs)."""
    return min(37 + 13 * tokens // 1000, 145)


def measured(root: Path) -> dict:
    out = subprocess.run([sys.executable, str(SKILLS / "canon" / "scripts" / "canon_stats.py"), str(root), "--top", "100000"],
                         capture_output=True, encoding="utf-8", errors="replace")
    if out.returncode:
        sys.exit("targets: " + (out.stderr.strip().splitlines() or ["canon_stats failed"])[-1])
    return json.loads(out.stdout)


def targets(root: Path, core: list[str], top: int) -> list[dict]:
    data, log = measured(root), past(root)
    hot = {h["file"]: h for h in data["history"].get("hotspots", [])}
    untested = {f["file"] for f in data["tests"]["untested_largest"]}
    rows = []
    for file, tokens in ((f["file"], f["tokens"]) for f in data["size"]["largest_files"] if f["kind"] == "source"):
        if not tokens:
            continue
        h = hot.get(file, {})
        changes = h.get("changes", 0)
        rows.append({"file": file, "core": file in core, "changes": changes, "complexity": h.get("max_complexity"),
                     "tested": file not in untested, "tokens": tokens, "cost_k": cost(tokens),
                     "risk": max(changes, 1) * tokens * (1 if file not in untested else 2)})
    rows.sort(key=lambda r: (not r["core"], -r["risk"], r["file"]))
    for r in rows[:top]:
        r["attacked"] = [{"angle": a["angle"], "at": a["at"][:10], "bugs": a.get("bugs"),
                          "lines_changed_since": changed_since(root, a["commit"], r["file"])}
                         for a in log if r["file"] in a["files"]]
    return rows[:top]


def record(root: Path, files: list[str], angle: str, commit: str, found: str) -> dict:
    sha = (git(root, "rev-parse", "--verify", "--quiet", f"{commit}^{{commit}}") or "").strip()
    if not sha:
        sys.exit(f"targets: no commit {commit!r} here; nothing written")
    # the name the offer knows the file by: ./src/x.py is src/x.py, and a folder is no file
    files = [posixpath.normpath(f) for f in files]
    gone = [f for f in files if (git(root, "cat-file", "-t", f"{sha}:./{f}") or "").strip() != "blob"]
    if gone or not files:
        sys.exit(f"targets: no such file in {commit}: {', '.join(gone) or 'none given'}; nothing written")
    counts = {}
    for part in filter(None, found.split(",")):
        name, _, n = part.partition("=")
        if name.strip() not in FOUND or not n.strip().isdigit():
            sys.exit(f"targets: --found takes {', '.join(FOUND)}, each with a number, not {part!r}; nothing written")
        counts[name.strip()] = int(n)
    line = {"at": dt.datetime.now().astimezone().isoformat(timespec="seconds"), "files": files, "angle": angle,
            "commit": sha, **counts}
    path = log_path(root)
    path.parent.mkdir(parents=True, exist_ok=True)
    ignore = path.parent / ".gitignore"
    if not ignore.exists():
        ignore.write_text("*\n", encoding="utf-8")  # what the reviews leave stays out of the project's git
    with path.open("a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(line, ensure_ascii=False) + "\n")
    return line


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--top", type=int, default=8)
    ap.add_argument("--log", default="", metavar="FILES")
    ap.add_argument("--angle", default="")
    ap.add_argument("--commit", default="HEAD")
    ap.add_argument("--found", default="")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    p = Project.find(Path.cwd())
    if args.log:
        if not args.angle:
            sys.exit("targets: --log needs --angle; nothing written")
        files = [f.strip().replace("\\", "/") for f in args.log.split(",") if f.strip()]
        out = record(p.root, files, args.angle, args.commit, args.found)
    else:
        out = targets(p.root, p.cfg.get("core", []), args.top)
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
