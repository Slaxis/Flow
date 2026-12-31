"""Where an attack pays most (F60): what bare /hostile reads before it offers its five.

  targets.py                      the files worth attacking, as JSON, the riskiest first
  targets.py --known FILE[,FILE]  what the review already knows there (F88), as JSON: the open items of the plan that
                                  speak of it, the design questions it already asked, the angles already spent
  targets.py --log FILE[,FILE] --angle NAME --commit REV [--found bugs=1,hypotheses=0,questions=2,tokens=90000]
             [--question TEXT]... one line in .flow/hostile/log.jsonl: what was attacked, with what, and what came

The order: the files of `core` (flow.json) first; in each group the hotspots of the canon (changes × tokens), a file no
test reaches counting double. It opens no agent and judges no angle: that takes reading the file, and is the skill's.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import posixpath
import re
import subprocess
import sys
from pathlib import Path

SKILLS = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(SKILLS / "flow" / "scripts"))
from project.plan import Plan  # noqa: E402
from project.project import Project  # noqa: E402
from project.tables import cells, state_column  # noqa: E402

FOUND = ("bugs", "old", "known", "hypotheses", "questions", "tokens")
# An item the review found says so in its row, or names its red test. One about the review itself comes too: no word
# tells them apart in every project, and one line too many costs less than a bug found again.
BY_REVIEW = re.compile(r"revis[ãa]o hostil|hostile review|\.flow/hostile/", re.IGNORECASE)
FIXED = ("dev", "done")  # from here on its test runs in the suite: the bug is no longer in the code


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
        r["attacked"] = spent(root, log, r["file"])
    return rows[:top]


def spent(root: Path, log: list[dict], file: str) -> list[dict]:
    return [{"angle": a["angle"], "at": a["at"][:10], "bugs": a.get("bugs"),
             "lines_changed_since": changed_since(root, a["commit"], file)} for a in log if file in a["files"]]


def proofs(p: Project) -> dict[str, str]:
    """The row of each item in the checklist, after its state: there is its red test."""
    out, col = {}, None
    for line in p.read("checklist").splitlines():
        row = cells(line) if line.lstrip().startswith("|") else []
        if row and row[0] == "Id":
            col = state_column(row)
        elif col is not None and row and p.item.match(row[0]):
            out[row[0]] = " ".join(row[col + 1:])
    return out


def in_repo(root: Path, file: str) -> str:
    """The name the log knows the file by, however it was typed: ./src/x.py, the whole path, another case on Windows."""
    try:
        return (root / file).resolve().relative_to(root.resolve()).as_posix()
    except ValueError:
        return posixpath.normpath(file)


def names(text: str, file: str) -> bool:
    """Whether the text gives the file by its name or the end of its path: test_frete.py is not frete.py, and
    admin/views.py is not shop/views.py."""
    words = (w.replace("\\", "/").rstrip(".").removeprefix("./") for w in re.findall(r"[\w./\\\[\]@-]+", text))
    return any(w and (f"/{file}".endswith(f"/{w}") or w.endswith(f"/{file}")) for w in words)


def known(p: Project, files: list[str]) -> dict:
    """What is already known of these files. The plan is the list: an item leaves it when it is fixed."""
    files = [in_repo(p.root, f) for f in files]
    gone = [f for f in files if not (p.root / f).is_file() or Path(f).is_absolute()]
    if gone or not files:
        sys.exit(f"targets: no such file: {', '.join(gone) or 'none given'}")
    plan, proof, log = Plan.load(p), proofs(p), past(p.root)
    items = []
    for i in plan["features"]:
        text = f"{plan['titles'].get(i, '')} {proof.get(i, '')}"
        if plan["state"].get(i) not in FIXED and BY_REVIEW.search(text):
            items.append({"id": i, "names_file": any(names(text, f) for f in files), "what": plan["titles"].get(i, ""), "proof": proof.get(i, "")})
    items.sort(key=lambda x: not x["names_file"])
    asked = [q for a in log if set(files) & set(a["files"]) for q in a.get("asked", [])]
    return {"items": items, "asked": list(dict.fromkeys(asked)), "angles": {f: spent(p.root, log, f) for f in files}}


def record(root: Path, files: list[str], angle: str, commit: str, found: str, asked: list[str]) -> dict:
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
            "commit": sha, **counts, **({"asked": asked} if asked else {})}
    path = log_path(root)
    path.parent.mkdir(parents=True, exist_ok=True)
    ignore = path.parent / ".gitignore"
    if not ignore.exists():
        ignore.write_text("*\n", encoding="utf-8")  # what the reviews leave stays out of the project's git
    with path.open("a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(line, ensure_ascii=False) + "\n")
    return line


def typed(files: str) -> list[str]:
    return [f.strip().replace("\\", "/") for f in files.split(",") if f.strip()]


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--top", type=int, default=8)
    ap.add_argument("--known", default="", metavar="FILES")
    ap.add_argument("--log", default="", metavar="FILES")
    ap.add_argument("--angle", default="")
    ap.add_argument("--commit", default="HEAD")
    ap.add_argument("--found", default="")
    ap.add_argument("--question", action="append", default=[], metavar="TEXT")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    p = Project.find(Path.cwd())
    if args.log:
        if not args.angle:
            sys.exit("targets: --log needs --angle; nothing written")
        out = record(p.root, typed(args.log), args.angle, args.commit, args.found, args.question)
    elif args.known:
        out = known(p, typed(args.known))
    else:
        out = targets(p.root, p.cfg.get("core", []), args.top)
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
