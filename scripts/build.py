"""Build the package of Flow in one command, or stop and say why.

    python scripts/build.py              the suite, the provenance scan, then dist/flow-<version>.zip
    python scripts/build.py --repo DIR   the same, on another checkout (the tests use it)

A package leaves only when, in this order:

1. the tree is clean: `git archive` packs the last commit, so a change not committed would be left out
   of the zip without a word;
2. the suite is green (`python -m unittest discover -s tests`);
3. the provenance scan finds none of the terms of `.claude/scan-terms.txt` in the tree of any commit, in
   any commit message or author. The terms are regular expressions, one per line, matched without case;
   the file is local and never committed. With no file, nothing is built: a package is never unscanned.

The zip is `dist/flow-<version>.zip`, the version read from `skills/flow/VERSION`; older zips in `dist/`
are removed.
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

TERMS = Path(".claude") / "scan-terms.txt"


class Stop(Exception):
    """The build cannot go on; the message says why."""


def git(repo: Path, *args: str) -> str:
    run = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, encoding="utf-8")
    if run.returncode != 0:
        raise Stop(f"git {' '.join(args)}: {run.stderr.strip()}")
    return run.stdout


def clean(repo: Path) -> None:
    dirty = [line for line in git(repo, "status", "--porcelain").splitlines() if line.strip()]
    if dirty:
        raise Stop("the tree has changes not committed, which the zip would leave out:\n  "
                   + "\n  ".join(dirty[:10]))


def suite(repo: Path) -> str:
    run = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", "tests"], cwd=repo,
                         capture_output=True, text=True, encoding="utf-8")
    last = (run.stderr.strip().splitlines() or ["(no output)"])[-1]
    if run.returncode != 0:
        raise Stop("the suite is red:\n" + "\n".join(run.stderr.strip().splitlines()[-15:]))
    ran = re.search(r"Ran (\d+) tests?", run.stderr)
    return f"{ran[1] if ran else '?'} tests, {last}"


def terms(repo: Path) -> list[re.Pattern]:
    path = repo / TERMS
    if not path.is_file():
        raise Stop(f"no {TERMS.as_posix()}: the provenance scan has nothing to look for, so nothing is built")
    out = []
    for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        line = line.strip()
        if line and not line.startswith("#"):
            try:
                out.append(re.compile(line, re.I))
            except re.error as e:
                raise Stop(f"{TERMS.as_posix()}:{n}: `{line}` is not a regular expression ({e})")
    if not out:
        raise Stop(f"{TERMS.as_posix()} lists no term: nothing is built unscanned")
    return out


def scan(repo: Path, found_terms: list[re.Pattern]) -> int:
    """Every blob of every commit, and every message and author. Returns how many blobs were read."""
    hits: list[str] = []
    seen: set[str] = set()
    for line in git(repo, "rev-list", "--all", "--objects").splitlines():
        sha, _, name = line.partition(" ")
        if not name or sha in seen:
            continue
        seen.add(sha)
        if git(repo, "cat-file", "-t", sha).strip() != "blob":
            continue
        raw = subprocess.run(["git", "-C", str(repo), "cat-file", "blob", sha], capture_output=True).stdout
        text = raw.decode("utf-8", errors="replace")
        for t in found_terms:
            m = t.search(text)
            if m:
                ln = text.count("\n", 0, m.start()) + 1
                hits.append(f"{name}:{ln} (blob {sha[:7]}) matches `{t.pattern}`")
    for entry in git(repo, "log", "--all", "--format=%H%x00%an <%ae>%x00%B%x01").split("\x01"):
        if not entry.strip():
            continue
        sha, who, body = (entry.strip().split("\x00") + ["", ""])[:3]
        for t in found_terms:
            if t.search(who) or t.search(body):
                hits.append(f"commit {sha[:7]} (message or author) matches `{t.pattern}`")
    if hits:
        raise Stop("the provenance scan found:\n  " + "\n  ".join(sorted(set(hits))[:20]))
    return len(seen)


def package(repo: Path) -> Path:
    version = (repo / "skills" / "flow" / "VERSION").read_text(encoding="utf-8").strip()
    dist = repo / "dist"
    dist.mkdir(exist_ok=True)
    for old in dist.glob("flow-*.zip"):
        old.unlink()
    out = dist / f"flow-{version}.zip"
    git(repo, "archive", "--format=zip", f"--prefix=flow-{version}/", "-o", str(out), "HEAD")
    return out


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser(prog="build.py", description=__doc__.splitlines()[0])
    ap.add_argument("--repo", type=Path, default=Path(__file__).resolve().parents[1])
    repo = ap.parse_args(argv).repo.resolve()
    try:
        clean(repo)
        print(f"tree: clean at {git(repo, 'rev-parse', '--short', 'HEAD').strip()}")
        print(f"suite: {suite(repo)}")
        found = terms(repo)
        print(f"provenance: {len(found)} terms, {scan(repo, found)} objects of every commit, no match")
        out = package(repo)
        print(f"package: {out.relative_to(repo).as_posix()} ({out.stat().st_size // 1024} KB)")
    except Stop as e:
        print(f"build stopped: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
