"""Build the package of Flow in one command, or stop and say why.

    python scripts/build.py              the suite, the provenance scan, then dist/flow-<version>.zip
    python scripts/build.py --repo DIR   the same, on another checkout (the tests use it)

A package leaves only when, in this order:

1. the tree is clean: `git archive` packs the last commit, so a change not committed would be left out
   of the zip without a word;
2. the suite is green (`python -m unittest discover -s tests`);
3. the scan finds none of the terms of `.claude/scan-terms.txt` (where Flow came from, and what is private
   to its author) in the tree or the path of any file of any commit, in any commit message, author or
   committer, nor in the name, the message or the tagger of any tag. The terms are regular expressions, one per line, matched without case;
   the file is local and never committed. Of a whole PNG, only the compressed pixels are left out: two letters in a row
   there are chance, not text. With no file, nothing is built: a package is never unscanned.

The zip is `dist/flow-<version>.zip`, the version read from `skills/flow/VERSION`; older zips in `dist/`
are removed.

Beside it, the pack to send to people (T20): the pages of `SHARE` as they are in the last commit, and a
picture of the cheat sheet taken by a browser with no window (Chrome or Edge; `FLOW_BROWSER` names
another, `FLOW_BROWSER=none` skips the picture). No browser → no picture, and the build says so.
"""
from __future__ import annotations

import argparse
import os
import re
import shutil
import subprocess
import sys
import zlib
from pathlib import Path

TERMS = Path(".claude") / "scan-terms.txt"

# The pages that go with the zip, by their path in the repo and their name in dist/ (T20).
SHARE = {"flow-cheat-sheet.html": "flow-cheat-sheet.html",
         "research/canon-theory-folha.html": "flow-canon-theory.html",
         "flow-controller.html": "flow-controller.html"}
PICTURE = ("flow-cheat-sheet.html", "flow-cheat-sheet.png", "1200,900")
TONGUE = "#pt"  # the picture is the one the author sends: never the language of the machine that builds
BROWSERS = [r"C:\Program Files\Google\Chrome\Application\chrome.exe",
            r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
            "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
            "google-chrome", "chromium", "chromium-browser", "msedge"]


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
    # What the tests write comes in the code page of the machine, and the environment they see stays the author's: a letter
    # that is not UTF-8 is replaced, and the exit code decides (T104).
    run = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", "tests"], cwd=repo,
                         capture_output=True, text=True, encoding="utf-8", errors="replace")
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


PNG = b"\x89PNG\r\n\x1a\n"


def readable(body: bytes) -> bytes:
    """What of a blob the terms are searched in: all of it, except the compressed pixels (IDAT) of a PNG (T78). Its text
    chunks are read, unpacked when they are compressed, and so is what follows its end. A PNG with anything out of place
    (a size, a checksum, pixels that do not unpack, bytes left after them) is read whole, like any other file."""
    if not body.startswith(PNG):
        return body
    kept, pixels, at, kind = [], b"", len(PNG), b""
    try:
        while kind != b"IEND":
            size = int.from_bytes(body[at:at + 4], "big")
            end = at + 12 + size
            kind, data = body[at + 4:at + 8], body[at + 8:end - 4]
            if end > len(body) or zlib.crc32(kind + data) != int.from_bytes(body[end - 4:end], "big"):
                return body
            at = end
            if kind == b"IDAT":
                pixels += data
                continue
            said = [kind + b" " + data]
            if kind in (b"zTXt", b"iCCP"):
                said.append(zlib.decompress(data.split(b"\0", 1)[1][1:]))
            elif kind == b"iTXt" and data.split(b"\0", 1)[1][0]:
                said.append(zlib.decompress(data.split(b"\0", 1)[1][2:].split(b"\0", 2)[2]))
            kept += said
            if kind in (b"tEXt", b"zTXt"):  # Latin-1 by the format; the terms are searched in UTF-8
                kept += [text.decode("latin-1").encode("utf-8") for text in said]
        image = zlib.decompressobj()
        image.decompress(pixels)
        if not image.eof or image.unused_data:
            return body
    except (zlib.error, IndexError):
        return body
    return b"\n".join([*kept, body[at:]])


def scan(repo: Path, found_terms: list[re.Pattern]) -> int:
    """Every blob of every commit and its path, every message, author and committer, and every ref with what a tag
    says. Returns how many blobs were read."""
    hits: list[str] = []
    names: dict[str, str] = {}
    for line in git(repo, "rev-list", "--all", "--objects").splitlines():
        sha, _, name = line.partition(" ")
        if name and sha not in names:
            names[sha] = name
    # One git process reads every object: `cat-file --batch` answers "<sha> <type> <size>\n<content>\n".
    feed = "".join(f"{sha}\n" for sha in names).encode()
    out = subprocess.run(["git", "-C", str(repo), "cat-file", "--batch"], input=feed, capture_output=True).stdout
    at = 0
    while at < len(out):
        eol = out.index(b"\n", at)
        sha, kind, size = out[at:eol].decode().split()
        body = out[eol + 1:eol + 1 + int(size)]
        at = eol + 1 + int(size) + 1
        if kind != "blob":
            continue
        text = readable(body).decode("utf-8", errors="replace")
        for t in found_terms:
            m = t.search(text)
            if m:
                ln = text.count("\n", 0, m.start()) + 1
                hits.append(f"{names[sha]}:{ln} (blob {sha[:7]}) matches `{t.pattern}`")
    # A path by itself, not from `names`: a file moved with the same content is one object with two paths.
    paths = set(git(repo, "-c", "core.quotePath=false", "log", "--all", "-m", "--root", "--no-renames", "--name-only",
                    "--format=").splitlines())
    said = [(f"path {p}", p) for p in paths if p]
    for what, where, form, command in (
            ("commit", "message or author", "%H%x00%an <%ae> %cn <%ce>%n%B%x01", ("log", "--all")),
            ("ref", "name, message or tagger", "%(refname:short)%00%(refname) %(taggername) %(taggeremail) %(contents)%01",
             ("for-each-ref",))):
        for entry in git(repo, *command, f"--format={form}").split("\x01"):
            key, _, text = entry.strip().partition("\x00")
            if key:
                said.append((f"{what} {key[:7] if what == 'commit' else key} ({where})", text))
    hits += [f"{where} matches `{t.pattern}`" for where, text in said for t in found_terms if t.search(text)]
    if hits:
        raise Stop("the provenance scan found:\n  " + "\n  ".join(sorted(set(hits))[:20]))
    return len(names)


def package(repo: Path) -> Path:
    version = (repo / "skills" / "flow" / "VERSION").read_text(encoding="utf-8").strip()
    dist = repo / "dist"
    dist.mkdir(exist_ok=True)
    for old in dist.glob("flow-*.zip"):
        old.unlink()
    out = dist / f"flow-{version}.zip"
    git(repo, "archive", "--format=zip", f"--prefix=flow-{version}/", "-o", str(out), "HEAD")
    return out


def browser() -> str | None:
    named = os.environ.get("FLOW_BROWSER")
    if named:
        return None if named == "none" else named
    for b in BROWSERS:
        if Path(b).is_file() or shutil.which(b):
            return b
    return None


def share(repo: Path) -> list[str]:
    """The pages of SHARE, from the last commit, into dist/; then the picture of the cheat sheet."""
    dist = repo / "dist"
    tracked = set(git(repo, "ls-files").split("\n"))
    out = []
    for src, name in SHARE.items():
        if src in tracked:
            (dist / name).write_bytes(subprocess.run(["git", "-C", str(repo), "show", f"HEAD:{src}"],
                                                     capture_output=True, check=True).stdout)
            out.append(name)
    page, picture, size = PICTURE
    if page in out:
        b = browser()
        if not b:
            out.append(f"(no browser: no {picture})")
        else:
            png = dist / picture
            png.unlink(missing_ok=True)
            subprocess.run([b, "--headless=new", "--disable-gpu", "--hide-scrollbars", f"--window-size={size}",
                            f"--screenshot={png}", (dist / page).as_uri() + TONGUE], capture_output=True, timeout=60)
            out.append(picture if png.is_file() else f"(the browser made no {picture})")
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
        print(f"to send: {', '.join(share(repo)) or 'nothing more'}")
    except Stop as e:
        print(f"build stopped: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
