"""What the history of git says: how often each file changes, and which change together."""
import datetime
import os
import re
import subprocess
from collections import Counter

from .files import read_text
from .graph import package_of

# Fewer commits with 2+ code files than this, and the ratio of cross commits says nothing (F40).
MIN_MULTI_COMMITS = 10


def listed(root, *args):
    """What a command of git with `-z` lists; one git refuses says why."""
    r = subprocess.run(["git", "-C", root, *args], capture_output=True)
    if r.returncode:
        raise ValueError(f"git {' '.join(args)}: " + r.stderr.decode("utf-8", "replace").strip())
    return [f for f in r.stdout.decode("utf-8", "replace").split("\0") if f]


def files_at(root, rev):
    return listed(root, "ls-tree", "-r", "--name-only", "-z", rev)


def renames(root, rev):
    """What git says of the files since the revision: the path of before of each one it saw move, and the other paths that
    are gone or were changed."""
    out, was, left = iter(listed(root, "diff", "--relative", "--name-status", "-M", "--diff-filter=DMR", "-z", rev, "--")), {}, []
    for status in out:  # R100, the old path, the new one; D or M, the path
        path = next(out)
        if status.startswith("R"):
            was[next(out)] = path
        else:
            left.append(path)
    return was, left


def alike(one, other):
    """How much of the larger of two texts is in the other, by their lines; git calls it a move from a half on."""
    a, b = (Counter(line.strip() for line in text.splitlines() if line.strip()) for text in (one, other))
    size = lambda lines: sum(len(line) * n for line, n in lines.items())
    return size(a & b) / max(size(a), size(b), 1)


def moved_by_hand(root, rev, new, left):
    """The moves git does not see: of a file not added yet, or that left something in its old path (an import from the new
    one). What was there is now in the new file, and no longer in the old; each path of before went to one place."""
    today = lambda f: read_text(os.path.join(root, f)) or ""
    gone = {p: text for p in left if (text := text_at(root, rev, p)) and alike(text, today(p)) < 0.5} if new else {}
    pairs = sorted(((alike(gone[p], text), p, f) for f in new for text in [today(f)] for p in gone
                    if os.path.splitext(p)[1] == os.path.splitext(f)[1]), reverse=True)
    was = {}
    for share, p, f in pairs:
        if share >= 0.5 and f not in was and p not in was.values():
            was[f] = p
    return was


def at_revision(root, rev, files):
    """Each of these files as the revision had it: its path there, by a rename too, or None for one that is new."""
    there = set(files_at(root, rev))
    was, left = renames(root, rev)
    was.update(moved_by_hand(root, rev, [f for f in dict.fromkeys(files) if f not in was and f not in there], left))
    return {f: was.get(f, f if f in there else None) for f in files}


def text_at(root, rev, path):
    return subprocess.run(["git", "-C", root, "show", f"{rev}:./{path}"], capture_output=True).stdout.decode("utf-8", "replace")


def moved(path):
    """What `git log --numstat` writes of a rename, `src/{old => new}/x.py` or `x.py => y.py`: the two paths."""
    old, new = (re.sub(r"\{([^}]*) => ([^}]*)\}", side, path) for side in (r"\1", r"\2"))
    if " => " in old:
        old, new = path.split(" => ", 1)
    return old.replace("//", "/"), new.replace("//", "/")


def read_log(text):
    """The commits, the newest first, each file under the name it has today: the history follows a file that moved."""
    commits, now, before = [], {}, {}  # now: a name of the past -> the one of today; before: the renames of the commit being read
    for line in text.splitlines():
        if line.startswith("@@"):
            now.update(before)  # from here on, the commits are older than these renames
            before = {}
            commits.append({"ts": int(line.split()[1]), "files": []})
        elif commits and len(parts := line.split("\t")) == 3:
            old, new = moved(parts[2])
            today = now.get(new, new)
            if old != new:
                before[old] = today
            commits[-1]["files"].append((today, sum(int(n) for n in parts[:2] if n.isdigit())))
    return commits


def git_history(root, files, top, code=None, program_of=None):
    """`program_of`: the folder of the program of a file, for the files of one; the folders of a program are one package (T103)."""
    package = lambda f: (program_of or {}).get(f) or package_of(f)
    if not os.path.isdir(os.path.join(root, ".git")):
        return {"available": False, "reason": "not a git repository"}
    head = subprocess.run(["git", "-C", root, "rev-parse", "--verify", "-q", "HEAD"], capture_output=True)
    if head.returncode != 0:
        return {"available": True, "commits": 0}
    try:
        r = subprocess.run(["git", "-C", root, "log", "--no-merges", "-M", "--numstat", "--format=@@%H %ct"],
                           capture_output=True, check=True)
    except (OSError, subprocess.CalledProcessError) as e:
        return {"available": False, "reason": f"git log failed: {e}"}
    commits = read_log(r.stdout.decode("utf-8", "replace"))
    if not commits:
        return {"available": True, "commits": 0}
    fileset = set(files)
    changes, churn = Counter(), Counter()
    co = Counter()
    for c in commits:
        fs = sorted({p for p, _ in c["files"] if p in fileset})
        for p, n in c["files"]:
            if p in fileset:
                churn[p] += n
        for p in fs:
            changes[p] += 1
        if 2 <= len(fs) <= 30:  # giant commits (formatting, mass renames) pollute the coupling
            for a in range(len(fs)):
                for b in range(a + 1, len(fs)):
                    co[(fs[a], fs[b])] += 1
    # coupling by the history, only between code files (no tests): it holds for any language
    code = set(code) if code is not None else fileset
    pairs, multi, cross = Counter(), 0, 0
    for c in commits:
        fs = sorted({p for p, _ in c["files"] if p in code})
        if not 2 <= len(fs) <= 30:
            continue
        multi += 1
        cross += len({package(f) for f in fs}) > 1
        for a in range(len(fs)):
            for b in range(a + 1, len(fs)):
                pairs[(fs[a], fs[b])] += 1
    cochange = []
    for (a, b), n in pairs.items():
        degree = n / min(changes[a], changes[b])
        if n >= 3 and degree >= 0.5:
            cochange.append({"a": a, "b": b, "co_changes": n, "degree": round(degree, 2),
                             "same_package": package(a) == package(b)})
    cochange.sort(key=lambda x: (-x["co_changes"], -x["degree"]))
    first, last = min(c["ts"] for c in commits), max(c["ts"] for c in commits)
    coupling = []
    for (a, b), n in co.items():
        if n >= 3:
            degree = n / min(changes[a], changes[b])
            if degree >= 0.5 and package(a) != package(b):
                coupling.append({"a": a, "b": b, "co_changes": n, "degree": round(degree, 2)})
    coupling.sort(key=lambda x: (-x["co_changes"], -x["degree"]))
    return {
        "available": True,
        "commits": len(commits),
        "first": datetime.datetime.fromtimestamp(first, datetime.timezone.utc).date().isoformat(),
        "last": datetime.datetime.fromtimestamp(last, datetime.timezone.utc).date().isoformat(),
        "changes": changes,
        "churn": churn,
        "change_coupling_cross_package": coupling[:top],
        "code_commits_multi_file": multi,
        "cross_package_commit_ratio": round(cross / multi, 2) if multi >= MIN_MULTI_COMMITS else None,
        "programs": sorted({p for f, p in (program_of or {}).items() if p != package_of(f)}),  # read as one package each
        "cochange_pairs": len(cochange),
        "cochange_code": cochange[:top],
    }
