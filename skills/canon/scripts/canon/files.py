"""The files of a repo: which they are, their text, and the lines repeated among them."""
import hashlib
import os
import re
import subprocess
from collections import Counter, defaultdict

EXCLUDED_DIRS = {
    ".git", ".hg", ".svn", "node_modules", ".venv", "venv", "env", "__pycache__", ".mypy_cache",
    ".pytest_cache", ".ruff_cache", ".tox", ".nox", "dist", "build", ".next", ".nuxt", "coverage",
    "htmlcov", ".idea", ".vscode", "target", ".gradle", "vendor", ".flow", "site-packages",
    ".eggs", ".cache", ".parcel-cache", ".turbo", "out",
}

DUP_WINDOW = 6


def list_files(root, use_git):
    """The files of the repo: `git ls-files` (it respects .gitignore) or a walk with the default exclusions."""
    if use_git and os.path.isdir(os.path.join(root, ".git")):
        try:
            r = subprocess.run(["git", "-C", root, "ls-files", "-co", "--exclude-standard", "-z"],
                               capture_output=True, check=True)
            files = [f for f in r.stdout.decode("utf-8", "replace").split("\0") if f]
            return sorted(f.replace("\\", "/") for f in files
                          if not any(p in EXCLUDED_DIRS for p in f.split("/")[:-1])
                          and os.path.isfile(os.path.join(root, f)))
        except (OSError, subprocess.CalledProcessError):
            pass
    out = []
    for d, dirs, names in os.walk(root):
        dirs[:] = sorted(x for x in dirs if x not in EXCLUDED_DIRS and not x.endswith(".egg-info"))
        for n in names:
            out.append(os.path.relpath(os.path.join(d, n), root).replace("\\", "/"))
    return sorted(out)


def nearest(files, rel):
    """Of the files that answer for one name, the nearest to `rel` by their folders: the one beside it, then the one with more
    folders in common, then the less deep; of two alike, the first."""
    here = rel.split("/")[:-1]
    def near(file):
        there = file.split("/")[:-1]
        return there == here, len(os.path.commonprefix([there, here])), -len(there)
    return max(files, key=near)


def read_text(path):
    try:
        with open(path, "rb") as f:
            raw = f.read()
    except OSError:
        return None
    if b"\0" in raw[:8192]:
        return None
    return raw.decode("utf-8", "replace")


def duplication(texts):
    """Lines of code in windows of DUP_WINDOW non-trivial lines that appear in more than one place."""
    windows = defaultdict(list)
    norm_lines = {}
    for rel, text in texts.items():
        lines = []
        for i, ln in enumerate(text.splitlines(), 1):
            s = re.sub(r"\s+", " ", ln.strip())
            if len(s) < 4 or s.startswith(("#", "//", "import ", "from ", "*", "/*", '"""', "'''")) or s in ("pass",):
                continue
            lines.append((i, s))
        norm_lines[rel] = lines
        for k in range(len(lines) - DUP_WINDOW + 1):
            chunk = "\n".join(s for _, s in lines[k:k + DUP_WINDOW])
            if len(chunk) < 120:
                continue
            h = hashlib.sha1(chunk.encode()).hexdigest()
            windows[h].append((rel, k))
    dup_lines = defaultdict(set)
    pairs = Counter()
    for occ in windows.values():
        if len(occ) < 2:
            continue
        files = sorted({r for r, _ in occ})
        for rel, k in occ:
            dup_lines[rel].update(i for i, _ in norm_lines[rel][k:k + DUP_WINDOW])
        for a in range(len(files)):
            for b in range(a + 1, len(files)):
                pairs[(files[a], files[b])] += 1
        if len(files) == 1:
            pairs[(files[0], files[0])] += 1
    total = sum(len(v) for v in norm_lines.values())
    duped = sum(len(v) for v in dup_lines.values())
    return {
        "window_lines": DUP_WINDOW,
        "code_lines_considered": total,
        "duplicated_lines": duped,
        "ratio": round(duped / total, 4) if total else 0,
        "top_files": [{"file": f, "duplicated_lines": len(v)} for f, v in
                      sorted(dup_lines.items(), key=lambda x: -len(x[1]))[:10]],
        "top_pairs": [{"a": a, "b": b, "shared_windows": n} for (a, b), n in pairs.most_common(10)],
    }
