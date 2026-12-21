"""The rc of a library, read from git (P59). Flow never cuts one: a tag `v1.2.0-rc2` on a commit of the library is an
rc of 1.2.0, cut by the author. Who uses the library proves it, and the verdict is a field of the notes line of the
project that was tested."""

from __future__ import annotations

import re
from pathlib import Path

from gitwatch import git
from scoreboard import ledger_lines

RC = re.compile(r"v(\d+)\.(\d+)\.(\d+)-rc\.?(\d+)")
FINAL = re.compile(r"v(\d+)\.(\d+)\.(\d+)")


def _order(tag: str) -> tuple[int, ...]:
    return tuple(map(int, RC.fullmatch(tag).groups()))


def final_of(tag: str) -> str:
    return tag.split("-rc")[0]


def own_repo(folder: Path) -> bool:
    """The folder is the top of a git repo of its own: inside another one, the tags git answers with are not its."""
    return git(folder, "rev-parse", "--show-prefix") == ""


def rc_at(checkout: Path) -> dict | None:
    """The rc a checkout stands on: the newest rc tag of its HEAD, unless the final of that version is there too."""
    if not own_repo(checkout):
        return None
    tags = (git(checkout, "tag", "--points-at", "HEAD") or "").split()
    rcs = sorted((t for t in tags if RC.fullmatch(t)), key=_order)
    if not rcs or final_of(rcs[-1]) in tags:
        return None
    return {"tag": rcs[-1], "commit": git(checkout, "rev-parse", "HEAD")}


def holds(checkout: Path, repo: Path, tag: str) -> bool:
    """The checkout holds the commit that the tag names in the library's own repo (F114). A final cut on the commit of
    an rc is already where the rc is, though the tag itself never reached the checkout."""
    if not own_repo(repo):
        return False
    sha = git(repo, "rev-parse", "-q", "--verify", f"refs/tags/{tag}^{{commit}}")
    return bool(sha) and git(checkout, "merge-base", "--is-ancestor", sha, "HEAD") is not None


def verdicts(p, asked: dict[str, list[str]]) -> dict[str, dict]:
    """What a hand test of this project says of each library of `uses` that stands on an rc (F111): ok when no note
    fell on it, or the requests the triage opened for it (`asked`, by the name of the library)."""
    out = {}
    for name, path in p.uses.items():
        at = rc_at(p.home / path)
        if at:
            mine = asked.get(name.lower(), [])
            out[name] = {**at, "ok": not mine, **({"requests": mine} if mine else {})}
    return out


def verdict_lines(rcs: dict[str, dict]) -> list[str]:
    return [f"🧪 {name} `{v['tag']}`: " + ("ok" if v["ok"] else f"pediu {', '.join(v['requests'])}")
            for name, v in rcs.items()]


# ---------------------------------------------------------------- the proof (F112)

def proving(repo: Path) -> dict | None:
    """The rc a library has in proof: its newest rc tag, while the final of that version is not cut."""
    if not own_repo(repo):
        return None
    tags = (git(repo, "tag", "--list", "v*") or "").split()
    rcs = sorted((t for t in tags if RC.fullmatch(t)), key=_order)
    if not rcs or final_of(rcs[-1]) in tags:
        return None
    return {"tag": rcs[-1], "commit": git(repo, "rev-parse", "-q", "--verify", f"refs/tags/{rcs[-1]}^{{commit}}")}


def stands_on(checkout: Path) -> str:
    """Where a checkout stands, in a word: the final of its HEAD, else its newest rc, else the short commit."""
    tags = (git(checkout, "tag", "--points-at", "HEAD") or "").split() if own_repo(checkout) else []
    finals = sorted((t for t in tags if FINAL.fullmatch(t)), key=lambda t: tuple(map(int, FINAL.fullmatch(t).groups())))
    rcs = sorted((t for t in tags if RC.fullmatch(t)), key=_order)
    return (finals or rcs or [git(checkout, "rev-parse", "--short=7", "HEAD") or "?"])[-1]


def users(lib) -> list[tuple]:
    """The projects of the workspace that check the library out, each with the folder of its checkout."""
    out = []
    for name in lib.ws.projects:
        other = lib.ws.project(name)
        path = other and next((v for k, v in other.uses.items() if k.lower() == lib.name.lower()), None)
        if path and other.home != lib.home:
            out.append((other, other.home / path))
    return out


def verdict_of(line: dict, lib: str, commit: str) -> dict | None:
    """What a notes line says of that commit of the library, or None."""
    return next((v for k, v in (line.get("rcs") or {}).items()
                 if k.lower() == lib.lower() and isinstance(v, dict) and v.get("commit") == commit), None)


def proof(lib) -> dict | None:
    """The rc of a library in proof and where each project that uses it stands (F112): moved (its checkout is on the
    commit of the rc), tested (the last hand test recorded with that commit), and ok or the requests that test
    opened. All of it read, from git and from the ledgers; None with no rc in proof or nobody to prove it."""
    if not lib.ws or not lib.name:
        return None
    rc = proving(lib.root)
    if rc is None:
        return None
    rows = []
    for other, checkout in users(lib):
        moved = own_repo(checkout) and git(checkout, "rev-parse", "HEAD") == rc["commit"]
        line = next((l for l in reversed(ledger_lines(other))
                     if l.get("kind") == "notes" and verdict_of(l, lib.name, rc["commit"])), None)
        v = verdict_of(line, lib.name, rc["commit"]) if line else None
        rows.append({"name": other.name, "title": other.title, "moved": moved,
                     "at": None if moved else stands_on(checkout), "tested": line.get("version") if line else None,
                     "ok": bool(v.get("ok")) if v else None, "requests": list(v.get("requests", [])) if v else []})
    return {**rc, "name": lib.name, "rows": rows} if rows else None


def tally(pr: dict) -> str:
    return f"{sum(r['ok'] is True for r in pr['rows'])} de {len(pr['rows'])} ok"


def proof_lines(pr: dict) -> list[str]:
    out = [f"🧪 {pr['name']} `{pr['tag']}` em prova · {tally(pr)}", "",
           "| Projeto | Movido | Testado | Veredito |", "|---|:-:|:-:|---|"]
    for r in pr["rows"]:
        moved = "✅" if r["moved"] else f"⏳ `{r['at']}`"
        tested = f"✅ v{r['tested']}" if r["tested"] else "⏳" if r["moved"] else ""
        verdict = "" if r["ok"] is None else "✅ ok" if r["ok"] else \
            "🔴 pediu " + ", ".join(f"{r['name']}:{i}" for i in r["requests"])
        out.append(f"| {r['title']} | {moved} | {tested} | {verdict} |")
    return out
