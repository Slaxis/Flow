"""What the history of git says: how often each file changes, and which change together."""
import datetime
import itertools
import os
import subprocess
from collections import Counter, defaultdict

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


def read_log(text):
    """The commits of `git log --numstat -z`, the newest first: the names come as they are, and those of a rename apart, after
    an entry with none."""
    commits = []
    parts = iter(text.split("\0"))
    for part in parts:
        part = part.lstrip("\n")
        if part.startswith("@@"):
            sha, ts, *parents = part[2:].split()
            commits.append({"sha": sha, "ts": int(ts), "parents": parents, "files": [], "moves": {}})
        elif part:
            added, taken, name = part.split("\t", 2)
            if not name:
                old, name = next(parts), next(parts)
                commits[-1]["moves"][old] = name
            commits[-1]["files"].append((name, sum(int(n) for n in (added, taken) if n.isdigit())))
    return commits


def order_moves(commits):
    """The commits that move files, by the name each one took, the oldest first; and in each commit, as bits of a number, the
    ones it already has behind it (`past`, itself too) and the ones that came out of it (`after`)."""
    by_sha, movers = {c["sha"]: c for c in commits}, defaultdict(list)
    bits = (1 << n for n in itertools.count())
    for c in reversed(commits):  # the parents before the children
        c["bit"] = next(bits) if c["moves"] else 0
        c["past"], c["after"] = c["bit"], 0
        for p in c["parents"]:
            c["past"] |= by_sha[p]["past"] if p in by_sha else 0
        for old in c["moves"]:
            movers[old].append(c)
    for c in commits:
        for p in c["parents"]:
            if p in by_sha:
                by_sha[p]["after"] |= c["after"] | c["bit"]
    return movers


def name_today(name, commit, movers, files):
    """The name a file of a commit has now. A move made beside the commit, in a branch it did not see, takes it too, unless
    there is a file with the old name today."""
    at, passed = commit, commit["past"]
    while True:
        moves = [m for m in movers.get(name, ()) if not m["bit"] & passed]
        ahead = [m for m in moves if m["bit"] & at["after"]]
        if not ahead and (not moves or name in files):
            return name
        at = (ahead or moves)[0]
        name, passed = at["moves"][name], passed | at["past"]


def follow(commits, files):
    """The commits that are no merge, each file under the name it has today: the history follows a file that moved."""
    movers = order_moves(commits)
    return [{"ts": c["ts"], "files": [(name_today(f, c, movers, files), n) for f, n in c["files"]]}
            for c in commits if len(c["parents"]) < 2]


def why_refused(root):
    """Why git does not open a repo that is there (its folder is of another user, git is not installed), in its first line;
    None when it does. A repo it refuses is not one with no commits (F249)."""
    try:
        r = subprocess.run(["git", "-C", root, "rev-parse", "--git-dir"], capture_output=True)
    except OSError as e:
        return f"git did not run: {e}"
    said = r.stderr.decode("utf-8", "replace").strip().splitlines()
    return (said[0].removeprefix("fatal: ") if said else f"git ended with {r.returncode}") if r.returncode else None


def git_history(root, files, top, code=None, program_of=None):
    """`program_of`: the folder of the program of a file, for the files of one; the folders of a program are one package (T103)."""
    package = lambda f: (program_of or {}).get(f) or package_of(f)
    if not os.path.isdir(os.path.join(root, ".git")):
        return {"available": False, "reason": "not a git repository"}
    refused = why_refused(root)
    if refused:
        return {"available": False, "refused": True, "reason": refused}
    head = subprocess.run(["git", "-C", root, "rev-parse", "--verify", "-q", "HEAD"], capture_output=True)
    if head.returncode != 0:
        return {"available": True, "commits": 0}
    try:
        r = subprocess.run(["git", "-C", root, "log", "--date-order", "-M", "--numstat", "-z", "--format=@@%H %ct %P"],
                           capture_output=True, check=True)
    except (OSError, subprocess.CalledProcessError) as e:
        return {"available": False, "refused": True, "reason": f"git log failed: {e}"}
    fileset = set(files)
    commits = follow(read_log(r.stdout.decode("utf-8", "replace")), fileset)
    if not commits:
        return {"available": True, "commits": 0}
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
