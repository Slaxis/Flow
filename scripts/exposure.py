"""How exposed the repo of Flow is, and which security level that turns on (T71, decision 0020).

    python scripts/exposure.py --cloners 3 --visitors 8     the two numbers of Insights > Traffic (unique, 14 days)
    python scripts/exposure.py ... --dry-run                says it and writes nothing

Run by the author when a release closes: GitHub keeps the traffic for 14 days only, so each run writes one
`kind: exposure` line in the ledger of this repo, which stays on this machine. The stars, the forks and the issues of
other people are asked of GitHub with no login. The traffic needs one, so its two numbers are typed. A number that
did not come is `?`, never 0. What only the author knows is said by a flag: --stranger (one of those people is
unknown to the author), --announce (Flow is about to be announced outside its testers), --publisher (a second person
can publish). What turns a level on is in levels.json. A level never goes down by itself.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import subprocess
import sys
from pathlib import Path

import locks

REPO = locks.REPO
LEVELS = json.loads((Path(__file__).resolve().parent / "levels.json").read_text(encoding="utf-8"))["levels"]
NUMBERS = ("cloners", "visitors", "stars", "forks", "issues")
PAGES = 10  # of 100 issues: GitHub answers 60 questions an hour with no login
SAID = {"announce": "Flow is about to be announced outside its testers",
        "stranger": "someone the author does not know starred, forked or opened an issue",
        "publisher": "a second person can publish"}


def whole(value) -> int | None:
    return value if type(value) is int and value >= 0 else None


def every_issue(api: str, repo: str) -> tuple[list | None, str | None]:
    """The issues of every page: a count of the first page alone would be a number that is not true."""
    out = []
    for page in range(1, PAGES + 1):
        some, why = locks.ask(api, repo, f"/issues?state=all&per_page=100&page={page}")
        if not isinstance(some, list):
            return None, why
        out += some
        if len(some) < 100:
            return out, None
    return None, f"more than {PAGES * 100} issues: not counted"


def public(api: str, repo: str) -> tuple[dict, list[str]]:
    """What anyone can read of the repo, and why each answer that did not come is missing."""
    about, why = locks.ask(api, repo, "")
    about = about if isinstance(about, dict) else {}
    issues, why_not = every_issue(api, repo)
    owner = str((about.get("owner") or {}).get("login") or repo.partition("/")[0]).lower()  # `origin` may name an old one
    others = None
    if isinstance(issues, list):
        others = sum(1 for i in issues if isinstance(i, dict)
                     and str((i.get("user") or {}).get("login")).lower() != owner)
    return ({"stars": whole(about.get("stargazers_count")), "forks": whole(about.get("forks_count")), "issues": others},
            [w for w in (why, why_not) if w])


def turned_on(numbers: dict, said: list[str]) -> list[tuple[dict, str]]:
    """Each trigger that was crossed: its level, and the reason in words."""
    out = []
    for level in LEVELS:
        cloners = numbers.get("cloners")
        if cloners is not None and cloners > level["cloners_over"]:
            out.append((level, f"{cloners} people cloned it in 14 days, more than {level['cloners_over']}"))
        out += [(level, SAID[word]) for word in level["said"] if word in said]
    return out


def history(path: Path) -> list[dict]:
    """The earlier `kind: exposure` lines; a line that cannot be read is left out."""
    out = []
    for text in path.read_text(encoding="utf-8-sig", errors="replace").splitlines() if path.is_file() else []:
        try:
            line = json.loads(text)
        except ValueError:
            continue
        if isinstance(line, dict) and line.get("kind") == "exposure":
            out.append(line)
    return out


def report(line: dict, past: list[dict], crossed: list[tuple[dict, str]]) -> list[str]:
    last = past[-1] if past else {}
    show = lambda n: "?" if n is None else str(n)
    out = [", ".join(f"{name} {show(line[name])}" + (f" (before {show(last.get(name))})" if last else "")
                     for name in NUMBERS)]
    out.append(f"level {line['level']}")
    out += [f"level {level['level']}, {level['name']}: {why}" for level, why in crossed]
    if line["level"] > max([1, *(lv["level"] for lv, _ in crossed)]):
        out.append(f"level {line['level']} was turned on before, and a level never goes down by itself")
    free = [i for lv in LEVELS if lv["level"] <= line["level"] for i in lv["items"]]
    if free:
        out.append(f"to build, if not built yet: {', '.join(free)}")
    if line["level"] < 2 and any(line[n] for n in ("stars", "forks", "issues")):
        out.append("someone starred, forked or opened an issue: if you do not know them, run again with --stranger")
    if line["cloners"] is None:
        out.append("cloners not given: read them in Insights > Traffic, and run again with --cloners <n> --visitors <n>")
    return out


def count(text: str) -> int:
    if not (text.isascii() and text.isdigit()):
        raise argparse.ArgumentTypeError(f"{text!r} is not a whole number")
    return int(text)


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser(prog="exposure.py", description=__doc__.splitlines()[0], allow_abbrev=False)
    ap.add_argument("--cloners", type=count, help="unique cloners of the last 14 days")
    ap.add_argument("--visitors", type=count, help="unique visitors of the last 14 days")
    for word, what in SAID.items():
        ap.add_argument(f"--{word}", action="store_true", help=what)
    ap.add_argument("--dry-run", action="store_true", help="write nothing")
    ap.add_argument("--api", default=locks.API, help=argparse.SUPPRESS)
    ap.add_argument("--repo", help=argparse.SUPPRESS)
    ap.add_argument("--ledger", type=Path, help=argparse.SUPPRESS)
    a = ap.parse_args(argv)
    repo = a.repo if a.repo is not None else locks.repo_of(subprocess.run(
        ["git", "-C", str(REPO), "remote", "get-url", "origin"], capture_output=True, text=True).stdout)
    if not locks.a_repo(repo):
        print("exposure: `origin` is not a GitHub repo", file=sys.stderr)
        return 2
    config = json.loads((REPO / ".claude" / "flow.json").read_text(encoding="utf-8")) if a.ledger is None else {}
    path = a.ledger or REPO / config.get("ledger", ".claude/flow-ledger.jsonl")

    seen, missing = public(a.api, repo)
    numbers = {"cloners": a.cloners, "visitors": a.visitors, **seen}
    said = [word for word in SAID if getattr(a, word)]
    past, crossed = history(path), turned_on(numbers, said)
    level = max([1, *(lv["level"] for lv, _ in crossed), *(whole(l.get("level")) or 1 for l in past)])
    line = {"at": dt.datetime.now().astimezone().isoformat(timespec="seconds"), "kind": "exposure",
            "version": (REPO / "skills" / "flow" / "VERSION").read_text(encoding="utf-8").strip(),
            **numbers, "said": said, "level": level}
    print("\n".join(report(line, past, crossed) + missing))
    if a.dry_run:
        print("nothing written")
        return 0
    path.parent.mkdir(parents=True, exist_ok=True)
    # A ledger edited by hand may end with no line break: the new line would be glued to the last, and both lost.
    glued = path.is_file() and path.read_bytes()[-1:] not in (b"", b"\n")
    with path.open("a", encoding="utf-8", newline="\n") as f:
        f.write("\n" * glued + json.dumps(line, ensure_ascii=False) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
