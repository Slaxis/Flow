"""The rc of a library, read from git (P59). Flow never cuts one: a tag `v1.2.0-rc2` on a commit of the library is an
rc of 1.2.0, cut by the author. Who uses the library proves it, and the verdict is a field of the notes line of the
project that was tested."""

from __future__ import annotations

import re
from pathlib import Path

from sources.gitwatch import git
from sources.lang import T
from project.project import DEFAULTS, Project
from ledger.ledger import ledger_lines

RC = re.compile(r"v(\d+)\.(\d+)\.(\d+)-rc\.?(\d+)")
FINAL = re.compile(r"v(\d+)\.(\d+)\.(\d+)")


def _order(tag: str) -> tuple[int, ...]:
    return tuple(map(int, RC.fullmatch(tag).groups()))


def final_of(tag: str) -> str:
    return tag.split("-rc")[0]


def own_repo(folder: Path) -> bool:
    """The folder is the top of a git repo of its own: inside another one, the tags git answers with are not its."""
    return git(folder, "rev-parse", "--show-prefix") == ""


def rc_at(checkout: Path, repo: Path | None = None) -> dict | None:
    """The rc a checkout stands on: the newest rc tag of its HEAD, unless the final of that version is there too.
    The tags are the checkout's own and those the library's own repo (`repo`) has on that commit: a checkout that
    was pulled to the commit of an rc stands on it, though the tag itself was never fetched."""
    if not own_repo(checkout):
        return None
    sha = git(checkout, "rev-parse", "HEAD")
    tags = set((git(checkout, "tag", "--points-at", "HEAD") or "").split())
    if sha and repo and own_repo(repo):
        tags |= set((git(repo, "tag", "--points-at", sha) or "").split())
    rcs = sorted((t for t in tags if RC.fullmatch(t)), key=_order)
    if not rcs or final_of(rcs[-1]) in tags:
        return None
    return {"tag": rcs[-1], "commit": sha}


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
        lib = Project.named(p.ws, name) if p.ws else None
        at = rc_at(p.home / path, lib.root if lib else None)
        if at:
            mine = asked.get(name.lower(), [])
            out[name] = {**at, "ok": not mine, **({"requests": mine} if mine else {})}
    return out


def verdict_lines(rcs: dict[str, dict]) -> list[str]:
    return [f"🧪 {name} `{v['tag']}`: " + ("ok" if v["ok"] else T("rc.asked", ids=", ".join(v["requests"])))
            for name, v in rcs.items()]


# ---------------------------------------------------------------- the proof (F112)

def proving(repo: Path, of: str | None = None) -> dict | None:
    """The rc a library has in proof: its newest rc tag, while the final of that version is not cut. With `of`, the
    newest rc of that version, whatever else was cut: what a prover's ok is read against (F113)."""
    if not own_repo(repo):
        return None
    tags = (git(repo, "tag", "--list", "v*") or "").split()
    rcs = sorted((t for t in tags if RC.fullmatch(t) and (of is None or final_of(t) == f"v{of}")), key=_order)
    if not rcs or (of is None and final_of(rcs[-1]) in tags):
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
        other = Project.named(lib.ws, name)
        path = other and next((v for k, v in other.uses.items() if k.lower() == lib.name.lower()), None)
        if path and other.home != lib.home:
            out.append((other, other.home / path))
    return out


def verdict_of(line: dict, lib: str, commit: str) -> dict | None:
    """What a notes line says of that commit of the library, or None."""
    return next((v for k, v in (line.get("rcs") or {}).items()
                 if k.lower() == lib.lower() and isinstance(v, dict) and v.get("commit") == commit), None)


def proof(lib, of: str | None = None) -> dict | None:
    """The rc of a library in proof and where each project that uses it stands (F112): moved (its checkout is on the
    commit of the rc), tested (the last hand test recorded with that commit), and ok or the requests that test
    opened. All of it read, from git and from the ledgers; None with no rc in proof or nobody to prove it."""
    if not lib.ws or not lib.name:
        return None
    rc = proving(lib.root, of)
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
    return {**rc, "name": lib.name, "provers": lib.provers, "rows": rows} if rows else None


def tally(pr: dict) -> str:
    return T("rc.tally", ok=sum(r["ok"] is True for r in pr["rows"]), all=len(pr["rows"]))


def proof_lines(pr: dict) -> list[str]:
    out = [T("rc.in_proof", name=pr["name"], tag=pr["tag"], tally=tally(pr)), "",
           T("rc.columns"), "|---|:-:|:-:|---|"]
    for r in pr["rows"]:
        who = r["title"] + (T("rc.prover") if r["name"].lower() in pr.get("provers", ()) else "")
        moved = "✅" if r["moved"] else f"⏳ `{r['at']}`"
        tested = f"✅ v{r['tested']}" if r["tested"] else "⏳" if r["moved"] else ""
        verdict = "" if r["ok"] is None else "✅ ok" if r["ok"] else \
            "🔴 " + T("rc.asked", ids=", ".join(f"{r['name']}:{i}" for i in r["requests"]))
        out.append(f"| {who} | {moved} | {tested} | {verdict} |")
    return out


# ---------------------------------------------------------------- the prover (F113)

NO_RC, MOVED_ON, WAITING, ASKED_FIX, PROVEN = "no rc", "moved on", "waiting", "asked", "ok"


def _plan_files(lib) -> set[str]:
    """The roadmap and the checklist, as git names them: they live under `root`, which is the top of the repo."""
    out = set()
    for key in ("roadmap", "checklist"):
        try:
            out.add((lib.root / lib.cfg.get(key, DEFAULTS[key])).resolve().relative_to(lib.root.resolve()).as_posix())
        except ValueError:
            pass
    return out


def _flow_folder(lib) -> str | None:
    """The folder of Flow's own files (`.claude/`), as git names it, when it is inside the repo."""
    try:
        return lib.cfg_path.parent.resolve().relative_to(lib.root.resolve()).as_posix() + "/"
    except ValueError:
        return None


def outside_plan(lib, old: str, new: str) -> list[str] | None:
    """The files that differ between two commits, without the roadmap, the checklist and Flow's own files."""
    changed = git(lib.root, "-c", "core.quotepath=false", "diff", "--no-renames", "--name-only", old, new)
    if changed is None:
        return None
    plan, flow = _plan_files(lib), _flow_folder(lib)
    return [f for f in changed.splitlines() if f not in plan and not (flow and f.startswith(flow))]


def changed_code(p, old: str, new: str) -> list[str] | None:
    """What a person tries that differs between two commits, whatever the history between them: a text (`.md`) is not it, nor what git
    ignores. None when git has one of them no more."""
    files = outside_plan(p, old, new)
    return None if files is None else [f for f in files if not f.endswith(".md") and f != ".gitignore"]


def moved_on(lib, commit: str) -> bool:
    """The library's branch is no longer what the rc proved: the rc is not in it, or a file outside the plan changed
    after it. The roadmap, the checklist and Flow's own files (`.claude/`) may move: they are not what a prover
    tests."""
    name = lib.integration
    ref = f"refs/heads/{name}" if name and git(lib.root, "rev-parse", "-q", "--verify", f"refs/heads/{name}") else "HEAD"
    if git(lib.root, "merge-base", "--is-ancestor", commit, ref) is None:
        return True
    return outside_plan(lib, commit, ref) != []


def prover_test(lib, version: str) -> dict | None:
    """The hand test of a library by who uses it (F113): the ok of every project its `flow.json` names in `provers`,
    for the newest rc of the version the library is at, while its code is the one of that rc. None when it names no
    prover; else `state` (no rc, moved on, waiting, asked, ok), the `tag`, when its commit was `cut`, the rows of its
    provers and who it `waits`."""
    if not lib.provers:
        return None
    pr = (proof(lib, version) or proving(lib.root, version)) if lib.ws and lib.name else None
    if pr is None:
        return {"state": NO_RC, "tag": None, "rows": [], "waits": list(lib.provers)}
    rows = [r for r in pr.get("rows", []) if (r["name"] or "").lower() in lib.provers]
    out = {"tag": pr["tag"], "rows": rows, "cut": git(lib.root, "log", "-1", "--format=%cI", pr["commit"]),
           "waits": [n for n in lib.provers if not any(r["name"].lower() == n and r["ok"] is not None for r in rows)]}
    if moved_on(lib, pr["commit"]):
        return {**out, "state": MOVED_ON}
    if any(r["ok"] is False for r in rows):
        return {**out, "state": ASKED_FIX}
    return {**out, "state": WAITING if out["waits"] else PROVEN}


def proven_rc(lib, version: str) -> str | None:
    """The commit of the newest rc of a version, when every prover the library names said ok to it, whatever came to the branch since."""
    pr = proof(lib, version) if lib.provers else None
    ok = {r["name"].lower() for r in pr["rows"] if r["ok"]} if pr else set()
    return pr["commit"] if pr and ok.issuperset(lib.provers) else None


# ---------------------------------------------------------------- the item of moving (F115)

def _rank(tag: str) -> tuple:
    """A final comes after every rc of its version."""
    return _order(tag) if RC.fullmatch(tag) else (*map(int, FINAL.fullmatch(tag).groups()), float("inf"))


def newest(repo: Path) -> str | None:
    """The newest version the library cut, an rc or a final."""
    tags = (git(repo, "tag", "--list", "v*") or "").split() if own_repo(repo) else []
    return max((t for t in tags if RC.fullmatch(t) or FINAL.fullmatch(t)), key=_rank, default=None)


def moving(now) -> dict[str, list[tuple[str, str]]]:
    """The open items that move the project to a version of a library of `uses`: the mark `lib@v1.2.0-rc2` in the
    row of an item not built yet. By library, the items and the tag each one names: the first of its row, so a row
    rewritten to a new rc may keep the old one in its dated note."""
    p = now.project
    if not p.uses:
        return {}
    mark = re.compile(r"(?<![\w.@-])(" + "|".join(re.escape(n) for n in p.uses) + r")@(v\d+\.\d+\.\d+(?:-rc\.?\d+)?)(?![\w-])(?!\.\w)", re.I)
    out: dict[str, list[tuple[str, str]]] = {}
    for item, text in now["titles"].items():
        if now["state"].get(item, "todo") in ("todo", "doing"):
            for typed, tag in mark.findall(text or ""):
                lib = next(k for k in p.uses if re.fullmatch(re.escape(k), typed, re.I))  # the name as `uses` has it
                rows = out.setdefault(lib, [])
                if all(i != item for i, _ in rows):  # the first mark of a row is where it moves to; a later one is its note
                    rows.append((item, tag.lower()))  # the tags Flow reads are lower case
    return out


def move_problems(now) -> list[str]:
    """One open item per library (F115): a new rc enters the item that is still open, never a second one."""
    return [T("rc.two_items", items=T("and").join(dict.fromkeys(i for i, _ in items)), lib=lib) for lib, items in moving(now).items() if len({i for i, _ in items}) > 1]


def move_lines(now) -> list[str]:
    """The library cut a version newer than the one its open item of moving names."""
    p = now.project
    out = []
    for lib, items in moving(now).items():
        other = Project.named(p.ws, lib) if p.ws else None
        new = newest(other.root if other else p.home / p.uses[lib])
        out += [T("rc.ahead", lib=lib, new=new, item=item, tag=tag)
                for item, tag in items if new and _rank(tag) < _rank(new)]
    return out
