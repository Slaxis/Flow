"""The last version the author approved and closed, kept: merged in `stable` and tagged, and it is exactly what was tested (F256, decision 0034).
Whether it is kept is read from git each time, never from a note. Nothing here leaves the machine: with a remote, who publishes is the author."""
from __future__ import annotations

from pathlib import Path

from sources.gitwatch import git
from sources.lang import T
from ledger.energy import moment
from ledger.ledger import ledger_lines
from project.plan import Plan, is_closed, read_road
from project.project import DEFAULTS, Project
from project.version import project_version, version
from release.proof import hand_tests, own_word, proven_commit
from release.rc import changed_code, outside_plan

LISTED = 3  # of the files that changed after the test


class NotKept(Exception):
    """Why the version cannot be kept, in the words of the author's language: nothing was written."""


def some(files: list[str]) -> str:
    return ", ".join(files[:LISTED]) + (f" +{len(files) - LISTED}" if len(files) > LISTED else "")


def has_remote(p: Project) -> bool:
    return bool(git(p.root, "remote"))


def _commit(p: Project, name: str | None) -> str | None:
    return git(p.root, "rev-parse", "-q", "--verify", f"{name}^{{commit}}") if name else None


def _inside(p: Project, old: str, new: str) -> bool:
    return git(p.root, "merge-base", "--is-ancestor", old, new) is not None


def _heads(p: Project) -> tuple[str | None, list[str]]:
    """The commit of the integration branch, and the names `stable` has here: its own and the one of the remote."""
    dev, stable = ((p.branches.get(k) or "").removeprefix("origin/") for k in ("integration", "stable"))
    if not dev or not stable or dev == stable:
        return None, []
    return _commit(p, f"refs/heads/{dev}"), [r for r in (f"refs/heads/{stable}", f"refs/remotes/origin/{stable}") if _commit(p, r)]


def keeps(p: Project) -> bool:
    """The project has a branch of the closed versions, apart from the one where the work is."""
    return all(_heads(p))


def _closed(rows: list[dict]) -> dict[tuple, list[str]]:
    """The releases already closed, by version: two may close with the same one."""
    out: dict[tuple, list[str]] = {}
    for r in rows:
        if is_closed(r["name"]):
            out.setdefault(version(r["name"].split(" ")[0]), []).append(r["name"])
    return out


def _closed_in(p: Project, at: str) -> set[tuple]:
    return set(_closed(read_road(p, _file(p, at, "roadmap"))["releases"]))


def _path(p: Project, key: str) -> str:
    return p.cfg.get(key, DEFAULTS[key])


def _file(p: Project, at: str, key: str) -> str:
    return git(p.root, "show", f"{at}:./{_path(p, key)}") or ""


def _since(p: Project, at: str, key: str, holds) -> str | None:
    """The commit of this line of work since which a file of the project says something."""
    found = None
    for sha in (git(p.root, "log", "--first-parent", "--format=%H", at, "--", _path(p, key)) or "").split():
        if not holds(sha):
            break
        found = sha
    return found


def _lines(p: Project, kind: str, v: tuple) -> list[dict]:
    return [l for l in ledger_lines(p) if l.get("kind") == kind and version(str(l.get("version"))) == v]


def _closing(p: Project, dev: str, v: tuple) -> str | None:
    """The commit that closed the version in the plan; where the plan is out of git, or moved to another path since, the one the ledger names."""
    found = _since(p, dev, "roadmap", lambda sha: v in _closed_in(p, sha))
    born_there = found and _commit(p, f"{found}^") and not _file(p, f"{found}^", "roadmap")
    if _file(p, dev, "roadmap") and not born_there:
        return found
    return next((sha for l in reversed(_lines(p, "release", v)) if (sha := _commit(p, l.get("head"))) and _inside(p, sha, dev)), found)


def _at(p: Project, sha: str) -> tuple:
    return version(project_version(_file(p, sha, "version")))


def _is_in(p: Project, ref: str, dev: str, v: tuple) -> bool:
    """The version is already in this branch, with a tag of its own or not: its plan has it closed, or it holds the tag, the commit the ledger names, or the very
    code that was closed. Its number alone says nothing: the branch may have been born with that one, or a higher one."""
    if max(_closed_in(p, ref), default=(0,)) >= v:
        return True
    known = [_commit(p, f"refs/tags/{_tag(v)}"), *(_commit(p, l.get("head")) for l in _lines(p, "release", v))]
    said = lambda sha: _at(p, sha) == v or not _file(p, sha, "version")  # a tag put on something else says nothing; one of before the file moved does
    if any(sha and _inside(p, sha, ref) and said(sha) for sha in known):
        return True
    return _at(p, ref) == v and bool(c := _closing(p, dev, v)) and changed_code(p, c, ref) == []


def _tag(v: tuple) -> str:
    return "v" + ".".join(map(str, v))


def unkept(now: Plan) -> dict | None:
    """The last closed version, when `stable` does not have it. None too when nothing is closed, or the project has nowhere to keep it. An older one is
    never asked for: the last one carries it."""
    p, closed = now.project, _closed(now.rows)
    dev, refs = _heads(p) if closed else (None, [])
    if not dev or not refs or any(_is_in(p, r, dev, max(closed)) for r in refs):
        return None
    v = max(closed)
    return {"v": v, "version": _tag(v)[1:], "names": closed[v], "remote": has_remote(p), "stable": p.branches["stable"].removeprefix("origin/"), "dev": dev}


def _before(a: str | None, b: str | None) -> bool:
    try:
        return moment(a) <= moment(b)
    except (TypeError, ValueError, AttributeError):
        return False


def _born(p: Project, closing: str, v: tuple) -> str | None:
    """The first commit of the branch at this version, not the one that put it back. None when the file that says it came with it: the version may be
    older than the file."""
    name = _tag(v)[1:]
    found = (git(p.root, "log", "--first-parent", "-m", "--reverse", "--format=%H", f"-S{name}", closing, "--", _path(p, "version")) or "").split()
    first = next((sha for sha in found if _at(p, sha) == v), None)
    return None if first and _commit(p, f"{first}^") and not _file(p, f"{first}^", "version") else first


def _noted_at(now: Plan, closing: str, v: tuple) -> str | None:
    """The commit of the author's own approval: the one its notes were typed at. A line of before F256 does not have it: then the last batch recorded in the
    version before those notes, and with none, where the version was born, which is the one sure thing."""
    p = now.project
    notes = next(iter(hand_tests(p, _tag(v)[1:])[-1:]), {})
    head = _commit(p, notes.get("head"))
    if head and _at(p, head) == v:
        return head
    last = [l for l in _lines(p, "feature", v) if _before(l.get("at"), notes.get("at"))][-1:]
    return _commit(p, last[0].get("head")) if last else _born(p, closing, v)


def what_was_tested(now: Plan, found: dict) -> tuple[str, list[str]]:
    """The commit to keep, the one of the close, once its code is the one that was approved, by the author or by the rc the provers said ok to; and
    the texts that changed since. The contents are compared, never the history."""
    p, v = now.project, found["v"]
    closing = _closing(p, found["dev"], v)
    if not closing:
        raise NotKept(T("keep.not_committed", v=found["version"]))
    own = _noted_at(now, closing, v) if own_word(now, found["version"]) else None
    seen = {sha: files for sha in (own, proven_commit(now, found["version"])) if sha and (files := changed_code(p, sha, closing)) is not None}
    if not seen:
        raise NotKept(T("keep.unknown", v=found["version"]))
    sha = min(seen, key=lambda s: len(seen[s]))
    if seen[sha]:
        raise NotKept(T("keep.changed", v=found["version"], files=some(seen[sha])))
    return closing, [f for f in outside_plan(p, sha, closing) if f.endswith(".md")]


def _open_at(p: Project, stable: str) -> str | None:
    """The folder where the branch is checked out: moving it under that folder would leave it dirty. One deleted by hand is none, unless it is locked: it
    may be in a disk that comes back."""
    for block in (git(p.root, "worktree", "list", "--porcelain") or "").split("\n\n"):
        lines = block.splitlines()
        folder = lines[0].removeprefix("worktree ") if lines else ""
        if f"branch refs/heads/{stable}" in lines and (Path(folder).exists() or any(l.startswith("locked") for l in lines)):
            return folder
    return None


def _own(p: Project, ref: str, closing: str) -> bool:
    """`stable` has something the version does not: files the version's line never had, or an older state put back over a newer one. After a merge, or a squash made
    by hand, it has the files of a commit of that line."""
    base = git(p.root, "merge-base", ref, closing)
    if not base:
        return True
    trees = lambda *what: (git(p.root, "log", "--topo-order", "--format=%T", *what) or "").split()
    place: dict[str, int] = {}
    for n, tree in enumerate(trees(closing)):
        place.setdefault(tree, n)
    now = place.get(trees("-1", ref)[0])
    before = [place[tree] for tree in [*trees("--first-parent", f"{closing}..{ref}"), *trees("-1", base)] if tree in place]
    return now is None or now > min(before)


def _written(sha: str | None) -> str:
    if sha is None:
        raise NotKept(T("keep.git"))
    return sha


def _merge(p: Project, found: dict, was: str, closing: str) -> str:
    """The commit `stable` goes to, tagged: the one an old tag already names when it holds both, else a merge with the files of the close. A tag
    that exists is never moved."""
    tag, name = _tag(found["v"]), "; ".join(found["names"])
    old = _commit(p, f"refs/tags/{tag}")
    if old and changed_code(p, old, closing) != []:
        raise NotKept(T("keep.tag", tag=tag))
    if old and _inside(p, was, old) and _inside(p, closing, old):
        return old
    sign = ["-S"] if git(p.root, "config", "--type=bool", "commit.gpgsign") == "true" else []
    new = _written(git(p.root, "commit-tree", *sign, f"{closing}^{{tree}}", "-p", was, "-p", closing, "-m", name))
    if not old:
        _written(git(p.root, "tag", "-a", tag, new, "-m", name.removeprefix(found["version"]).lstrip(" ,·:-") or name))
    return new


def keep(now: Plan, found: dict) -> tuple[str, list[str]]:
    """Merges the version in `stable` and tags it with no checkout: no file of the author is touched. Raises NotKept, with nothing written, when it
    would not be what was tested, or when `stable` went its own way. Gives what `what_was_tested` gives."""
    p = now.project
    (closing, texts), ref = what_was_tested(now, found), f"refs/heads/{found['stable']}"
    was, tag = _commit(p, ref), f"refs/tags/{_tag(found['v'])}"
    if _own(p, ref, closing):
        raise NotKept(T("keep.diverged", stable=found["stable"]))
    if folder := _open_at(p, found["stable"]):
        raise NotKept(T("keep.open", stable=found["stable"], folder=folder))
    had = _commit(p, tag)
    new = _merge(p, found, was, closing)
    if git(p.root, "update-ref", "-m", f"flow: {_tag(found['v'])} kept", ref, new, was) is None:
        if not had:  # the tag of a moment ago: with the branch where it was, nothing was written
            git(p.root, "update-ref", "-d", tag)
        raise NotKept(T("keep.git"))
    return closing, texts


def went_on(p: Project, found: dict, closing: str) -> bool:
    """The work went on after the close: what is kept is not the tip."""
    return bool(changed_code(p, closing, found["dev"]))
