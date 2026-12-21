"""The rc of a library, read from git (P59). Flow never cuts one: a tag `v1.2.0-rc2` on a commit of the library is an
rc of 1.2.0, cut by the author. Who uses the library proves it, and the verdict is a field of the notes line of the
project that was tested."""

from __future__ import annotations

import re
from pathlib import Path

from gitwatch import git

RC = re.compile(r"v(\d+)\.(\d+)\.(\d+)-rc\.?(\d+)")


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
