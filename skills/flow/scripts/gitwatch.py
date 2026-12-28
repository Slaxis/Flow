"""What git and the provider prove, for flow.py (T44): which branch exists, which was merged, which has an
open PR. It knows nothing of the plan and never imports flow.py: the states come in as arguments, and what
git and gh prove of them goes out."""
from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

from lang import T


def git(cwd: Path, *args: str) -> str | None:
    run = subprocess.run(["git", "-C", str(cwd), *args], capture_output=True, text=True, encoding="utf-8")
    return run.stdout.strip() if run.returncode == 0 else None


def gh(repo: Path, *args: str) -> list[dict] | None:
    """The PRs `gh` lists, or None when it fails. The only door to the provider: a test replaces it."""
    out = subprocess.run(["gh", "pr", "list", "--limit", "200", "--json", "number,headRefName", *args],
                         cwd=repo, capture_output=True, text=True, encoding="utf-8")
    return json.loads(out.stdout or "[]") if out.returncode == 0 else None


def _github_prs(p) -> tuple[dict, set, list[str]]:
    """The open PRs by branch, the branches whose PR was merged into the integration branch, and a note
    when the provider could not be asked."""
    if p.provider != "github":
        return {}, set(), []
    if not shutil.which("gh"):
        return {}, set(), [T("git.no_gh")]

    open_ = gh(p.root, "--state", "open")
    merged = gh(p.root, "--state", "merged", "--base", p.integration)
    notes = [T("git.gh_failed")] if open_ is None or merged is None else []
    return {pr["headRefName"]: pr for pr in open_ or []}, {pr["headRefName"] for pr in merged or []}, notes


def _observed_state(p, names: list[str], prs: dict, merged_prs: set, merge_parents: set) -> str:
    """What git and the provider prove of one feature's branch. Every copy counts, local and remote, and a
    leftover of the same id: the one a merge brought is the proof, and `dev` beats an open PR (F99)."""
    branches = {n.removeprefix("origin/") for n in names}
    if any(git(p.root, "rev-parse", n) in merge_parents for n in names) or branches & merged_prs:
        return "dev"
    return "review" if branches & set(prs) else "doing"


def _merge_parents(repo: Path, integ: str | None) -> set[str]:
    """The tips merge commits of the integration branch brought in. A branch is in dev when a merge commit
    brought it (not a fast-forward, which git cannot tell from a branch just cut from dev), or when the
    provider says its PR was merged. Both the local branch and its remote count: a merge not pushed yet is a
    merge (F97)."""
    if not integ:
        return set()
    name = integ.removeprefix("origin/")
    heads = [r for r in dict.fromkeys((name, f"origin/{name}")) if git(repo, "rev-parse", "--verify", "--quiet", r)]
    lines = (git(repo, "log", "--merges", "--format=%P", *heads) or "").splitlines()
    # a commit of the integration branch's own line is no feature's work, even when a merge names it: a branch
    # just cut from it, or a copy that never moved, would read as merged (found by the hostile review of F99)
    own = set((git(repo, "rev-list", "--first-parent", *heads) or "").split())
    return {sha for line in lines for sha in line.split()[1:]} - own


def _branches_of(refs: list[str], prefix: str, i: str) -> list[str]:
    return [r for r in refs if re.search(rf"(^|/){re.escape(prefix)}{re.escape(i)}(-|$)", r, re.I)]


def observe(p, state: dict[str, str], order: list[str]) -> tuple[dict[str, str], list[str]]:
    """The states git and the provider can prove, and the notes of what could not be checked. `state` is the
    written state of each feature, and `order` the states from first to last: a proof only moves one forward."""
    repo = p.root
    if git(repo, "rev-parse", "--git-dir") is None:
        return {}, [T("git.no_git")]
    if not p.integration:
        return {}, [T("git.no_integration")]
    prefix = p.branches.get("feature", "feature/")
    integ = next((r for r in (f"origin/{p.integration}", p.integration)
                  if git(repo, "rev-parse", "--verify", "--quiet", r)), None)
    notes = [] if integ else [T("git.no_branch", branch=p.integration)]
    refs = (git(repo, "for-each-ref", "--format=%(refname:short)", "refs/heads", "refs/remotes") or "").splitlines()
    prs, merged_prs, gh_notes = _github_prs(p)
    notes += gh_notes
    merge_parents = _merge_parents(repo, integ)
    rank = {s: k for k, s in enumerate(order)}
    seen = {}
    for i, s in state.items():
        names = _branches_of(refs, prefix, i)
        if s == "done" or not names:
            continue
        obs = _observed_state(p, names, prs, merged_prs, merge_parents)
        if rank[obs] > rank[s]:
            seen[i] = obs
    return seen, notes


def keep_out_of_git(path: Path) -> str | None:
    """The ledger is written after the commit it counts, so it can never be in that commit: it stays out of
    git, ignored by the repo that holds it. Returns the .gitignore written, if one was."""
    top = git(path.parent, "rev-parse", "--show-toplevel")
    if top is None:
        return None
    # --no-index: a ledger an older Flow committed is tracked, and git never calls a tracked file ignored (F98)
    if subprocess.run(["git", "-C", str(path.parent), "check-ignore", "--no-index", "-q", str(path)]).returncode == 0:
        return None
    top = Path(top)
    rel = path.resolve().relative_to(top.resolve()).as_posix()
    tracked = git(top, "ls-files", "--error-unmatch", "--", rel) is not None
    rel = re.sub(r"([\\\[\]*?!#])", r"\\\1", rel)  # a pattern in .gitignore, so each special character is escaped
    ignore = top / ".gitignore"
    # The file is the repo's (F93): only the two lines are added, in its own line ending, and the rest stays the
    # same bytes, whatever their encoding. A file that cannot be written stops nothing; it is said once.
    try:
        old = ignore.read_bytes() if ignore.is_file() else b""
        eol = b"\r\n" if b"\r\n" in old else b"\n"
        sep = b"" if not old or old.endswith(b"\n") else eol
        with ignore.open("ab") as f:
            f.write(sep + b"# Flow's ledger: written after each batch, never committed" + eol + f"/{rel}".encode() + eol)
    except OSError as e:
        print(T("git.ledger_not_ignored", why=e.strerror or e), file=sys.stderr)
        return None
    if tracked:
        print(T("git.ledger_tracked", path=path.resolve().relative_to(top.resolve()).as_posix()),
              file=sys.stderr)
    return str(ignore)


def exclude_here(path: Path) -> None:
    """A file of this machine only stays out of git by the clone's own .git/info/exclude: no tracked file changes, so a
    build underway sees nothing. Outside a repo, or where it cannot be written, nothing is done."""
    where, prefix = git(path.parent, "rev-parse", "--git-path", "info/exclude"), git(path.parent, "rev-parse", "--show-prefix")
    if where is None or prefix is None:
        return
    if subprocess.run(["git", "-C", str(path.parent), "check-ignore", "-q", str(path)]).returncode == 0:
        return
    exclude = path.parent / where.strip()
    rel = re.sub(r"([\\\[\]*?!#])", r"\\\1", prefix.strip() + path.name)
    try:
        exclude.parent.mkdir(parents=True, exist_ok=True)
        old = exclude.read_bytes() if exclude.is_file() else b""
        with exclude.open("ab") as f:
            f.write((b"" if not old or old.endswith(b"\n") else b"\n") + f"# Flow: of this machine only\n/{rel}\n".encode())
    except OSError:
        return
