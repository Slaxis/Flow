"""Measures a repository as a canon (Flow). Standard library only; it does not run the repo's code.

Usage:
  python canon_stats.py [ROOT] [--layers FILE] [--out FILE.json] [--history FILE.jsonl] [--top N] [--no-git]
  python canon_stats.py --pipeline      the machines that measure, in the order they run

Output: JSON with size, dependency graph, layers, tests, duplication, dead code
candidates and git history. Tokens are estimated (characters / 4).

What depends on the language comes from data: one file per language in `../languages/*.json`, and the
project can bring its own in `ROOT/.claude/canon/languages/` (they win over Flow's by the `name`).
Python is the exception: it uses the `ast`, which is exact.
"""
import argparse
import ast
import datetime
import fnmatch
import hashlib
import json
import math
import os
import re
import statistics
import subprocess
import sys
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict

SCHEMA = "canon-stats/0.1"
CHARS_PER_TOKEN = 4

EXCLUDED_DIRS = {
    ".git", ".hg", ".svn", "node_modules", ".venv", "venv", "env", "__pycache__", ".mypy_cache",
    ".pytest_cache", ".ruff_cache", ".tox", ".nox", "dist", "build", ".next", ".nuxt", "coverage",
    "htmlcov", ".idea", ".vscode", "target", ".gradle", "vendor", ".flow", "site-packages",
    ".eggs", ".cache", ".parcel-cache", ".turbo", "out",
}
# Research and experiment folders: code that is not the product, out of the coverage and of the code measures (F41).
RESEARCH_DIRS = {"research", "experiments", "notebooks", "scratch"}
# Fewer commits with 2+ code files than this, and the ratio of cross commits says nothing (F40).
MIN_MULTI_COMMITS = 10
GENERATED_NAMES = {
    "package-lock.json", "yarn.lock", "pnpm-lock.yaml", "poetry.lock", "uv.lock", "Pipfile.lock",
    "Cargo.lock", "composer.lock", "Gemfile.lock", "go.sum",
}
PY_EXT = {".py"}
LANG_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), os.pardir, "languages")
OTHER_CODE_EXT = {
    ".go", ".rs", ".java", ".kt", ".kts", ".scala", ".cs", ".fs", ".rb", ".php", ".swift", ".c",
    ".h", ".cpp", ".hpp", ".cc", ".m", ".r", ".R", ".jl", ".lua", ".sh", ".ps1", ".sql", ".dart",
    ".ex", ".exs", ".erl", ".clj", ".vue", ".svelte",
}
DOC_EXT = {".md", ".rst", ".txt", ".adoc", ".feature", ".html", ".htm", ".tex", ".ipynb"}
CONFIG_EXT = {".toml", ".yaml", ".yml", ".json", ".ini", ".cfg", ".env.example", ".xml", ".lock"}
ENTRY_STEMS = {"__main__", "main", "cli", "app", "manage", "wsgi", "asgi", "conftest", "setup",
               "server", "index", "run", "settings", "config", "noxfile", "tasks", "fabfile"}
SPEC_HINTS = ("spec/", "specs/", "requirements/", "features/", "docs/requirements", "docs/spec", "adr/",
              "docs/decisions/")
DUP_WINDOW = 6


# ----------------------------------------------------------------------------- files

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


# ----------------------------------------------------------------------------- languages

def load_languages(root=None):
    """Flow's languages, and the project's on top (the same `name` wins)."""
    found = {}
    dirs = [LANG_DIR] + ([os.path.join(root, ".claude", "canon", "languages")] if root else [])
    for d in dirs:
        if not os.path.isdir(d):
            continue
        for n in sorted(os.listdir(d)):
            if n.endswith(".json"):
                with open(os.path.join(d, n), encoding="utf-8") as f:
                    lang = json.load(f)
                lang["source_file"] = os.path.join(d, n).replace("\\", "/")
                found[lang["name"]] = lang
    return list(found.values())


def lang_of(rel, langs):
    ext = os.path.splitext(rel)[1]
    for lang in langs:
        if ext in lang["extensions"]:
            return lang
    return None


def is_test_path(rel, langs=()):
    parts = rel.lower().split("/")
    name = parts[-1]
    if any(p in ("test", "tests", "__tests__", "spec", "specs", "testing") for p in parts[:-1]):
        return True
    if re.match(r"(test_.*\.py|.*_test\.py|conftest\.py|.*_test\.go|.*Test\.java)$", parts[-1] if name else ""):
        return True
    return any(l.get("test_file") and re.search(l["test_file"], rel) for l in langs)


def classify(rel, langs=None):
    langs = load_languages() if langs is None else langs
    name = rel.rsplit("/", 1)[-1]
    ext = os.path.splitext(name)[1]
    if name in GENERATED_NAMES or name.endswith((".min.js", ".min.css", ".map")):
        return "generated"
    if ext in PY_EXT | OTHER_CODE_EXT or lang_of(rel, langs):
        if any(p in RESEARCH_DIRS for p in rel.lower().split("/")[:-1]):
            return "research"
        # specs in JS/TS under spec/ are tests; documents under spec/ are requirement
        return "test" if is_test_path(rel, langs) else "source"
    if ext in DOC_EXT or name.upper().startswith(("README", "CHANGELOG", "CONTRIBUTING", "LICENSE")):
        low = rel.lower()
        if ext == ".feature" or any(h in low for h in SPEC_HINTS):
            return "spec"
        return "doc"
    if ext in CONFIG_EXT or name.startswith(".") or name in ("Dockerfile", "Makefile", "Procfile"):
        return "config"
    return "other"


def read_text(path):
    try:
        with open(path, "rb") as f:
            raw = f.read()
    except OSError:
        return None
    if b"\0" in raw[:8192]:
        return None
    return raw.decode("utf-8", "replace")


def tokens(text):
    return math.ceil(len(text) / CHARS_PER_TOKEN)


def pct(values, q):
    if not values:
        return 0
    s = sorted(values)
    k = min(len(s) - 1, max(0, round(q * (len(s) - 1))))
    return s[k]


def dist(values):
    if not values:
        return {"n": 0}
    return {"n": len(values), "median": statistics.median(values), "p90": pct(values, 0.9), "max": max(values),
            "total": sum(values)}


# ----------------------------------------------------------------------------- Python

def py_module_name(root, rel):
    """The module name by Python's rule: it goes up while there is an __init__.py."""
    parts = rel[:-3].split("/")
    if parts[-1] == "__init__":
        parts = parts[:-1]
    d = os.path.dirname(rel)
    pkg = []
    while d and os.path.isfile(os.path.join(root, d, "__init__.py")):
        pkg.insert(0, os.path.basename(d))
        d = os.path.dirname(d)
    if not d:  # the root itself may be a package (e.g. measuring only src/mypackage)
        up = os.path.abspath(root)
        while os.path.isfile(os.path.join(up, "__init__.py")):
            pkg.insert(0, os.path.basename(up))
            up = os.path.dirname(up)
    stem = os.path.splitext(os.path.basename(rel))[0]
    if stem == "__init__":
        return ".".join(pkg) or os.path.basename(os.path.dirname(rel)) or stem
    return ".".join(pkg + [stem])


def complexity(node):
    """Approximate cyclomatic complexity (McCabe) of a function."""
    c = 1
    for n in ast.walk(node):
        if isinstance(n, (ast.If, ast.For, ast.AsyncFor, ast.While, ast.IfExp, ast.ExceptHandler)):
            c += 1
        elif isinstance(n, ast.BoolOp):
            c += len(n.values) - 1
        elif isinstance(n, ast.comprehension):
            c += len(n.ifs)
        elif hasattr(ast, "match_case") and isinstance(n, ast.match_case):
            c += 1
    return c


def py_analyze(text):
    """Imports (name, level) and measures of the functions/classes of a Python file."""
    try:
        tree = ast.parse(text)
    except (SyntaxError, ValueError):
        return None
    imports, funcs, classes = [], [], []
    tests = asserts = 0
    has_main = False
    for n in ast.walk(tree):
        if isinstance(n, ast.Import):
            imports += [(a.name, 0, None) for a in n.names]
        elif isinstance(n, ast.ImportFrom):
            imports.append((n.module or "", n.level, [a.name for a in n.names]))
        elif isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
            length = (getattr(n, "end_lineno", n.lineno) or n.lineno) - n.lineno + 1
            funcs.append({"name": n.name, "line": n.lineno, "lines": length, "complexity": complexity(n)})
            if n.name.startswith("test"):
                tests += 1
        elif isinstance(n, ast.ClassDef):
            methods = sum(isinstance(b, (ast.FunctionDef, ast.AsyncFunctionDef)) for b in n.body)
            length = (getattr(n, "end_lineno", n.lineno) or n.lineno) - n.lineno + 1
            classes.append({"name": n.name, "line": n.lineno, "lines": length, "methods": methods})
        elif isinstance(n, ast.Assert):
            asserts += 1
        elif isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr.startswith("assert"):
            asserts += 1
        elif isinstance(n, ast.If) and isinstance(n.test, ast.Compare):
            src = ast.dump(n.test)
            if "__name__" in src and "__main__" in src:
                has_main = True
    return {"imports": imports, "funcs": funcs, "classes": classes, "tests": tests, "asserts": asserts,
            "has_main": has_main}


def py_resolve(imp, importer_mod, is_pkg, index):
    """Resolves an import to internal modules (a list of names)."""
    name, level, names = imp
    if level:
        base = importer_mod.split(".")
        base = base if is_pkg else base[:-1]
        base = base[: len(base) - (level - 1)] if level > 1 else base
        full = ".".join([p for p in base + ([name] if name else []) if p])
    else:
        full = name
    found = []
    if names:
        for n in names:
            cand = f"{full}.{n}" if full else n
            if cand in index:
                found.append(cand)
    if not found:
        parts = full.split(".")
        while parts:
            cand = ".".join(parts)
            if cand in index:
                found.append(cand)
                break
            parts.pop()
    return found


# ----------------------------------------------------------------------------- languages by data

def strip_code(text, lang):
    """Takes out strings and comments, so that a name inside them does not count as a use."""
    for pat in lang.get("strings", ()):
        text = re.sub(pat, '""', text)
    c = lang.get("comment")
    if c:
        text = re.sub(re.escape(c) + r".*", "", text)
    return text


def resolve_path(spec, rel, lang, fileset, res_root):
    """A path written in the code → a file of the repo, by the `path` rules of the language."""
    rule = lang.get("path", {})
    prefix = rule.get("prefix")
    if prefix and spec.startswith(prefix):
        p = spec[len(prefix):]
        cands = [p] + ([res_root + "/" + p] if res_root else [])
        for c in cands:
            if c in fileset:
                return c
        # an addon lives in a subpath of the project that uses it: it matches by the end of the path
        tails = [f for f in fileset if p.endswith("/" + f)]
        return max(tails, key=len) if tails else None
    if rule.get("relative_only") and not spec.startswith("."):
        return None
    if not rule.get("relative"):
        return None
    base = os.path.normpath(os.path.join(os.path.dirname(rel), spec)).replace("\\", "/")
    stem, ext = os.path.splitext(base)
    cands = [base] + [stem + e for e in rule.get("swap_ext", {}).get(ext, ())]
    if rule.get("try_ext"):
        exts = sorted(lang["extensions"])
        cands += [base + e for e in exts]
        if rule.get("index"):
            cands += [base + "/" + rule["index"] + e for e in exts]
    for c in cands:
        if c in fileset:
            return c
    return None


def autoloads(lang, root, fileset, res_root):
    """Global names the project declares outside the code (Godot's autoload) → the file of each one."""
    rule = lang.get("autoload")
    if not rule:
        return {}
    cfg = [f for f in fileset if f.rsplit("/", 1)[-1] == rule["file"]]
    out = {}
    for f in cfg:
        text = read_text(os.path.join(root, f)) or ""
        section = None
        for line in text.splitlines():
            m = re.match(r"^\[(.+)\]\s*$", line)
            if m:
                section = m.group(1)
                continue
            if section == rule["section"]:
                m = re.match(rule["pattern"], line)
                if m:
                    dst = resolve_path(lang["path"]["prefix"] + m.group(2), f, lang, fileset, res_root)
                    if dst:
                        out[m.group(1)] = dst
    return out


def functions(text, lang):
    """Functions by indentation: each one goes up to the next line of code at the same level or above."""
    pat = lang.get("function")
    if not pat:
        return []
    lines = text.splitlines()
    c = lang.get("comment") or "\0"
    out = []
    for i, line in enumerate(lines):
        m = re.match(pat, line)
        if not m:
            continue
        indent = len(m.group(1).expandtabs(4))
        end = i
        for j in range(i + 1, len(lines)):
            s = lines[j].strip()
            if not s or s.startswith(c):
                continue
            row = lines[j].expandtabs(4)
            if len(row) - len(row.lstrip()) <= indent:
                break
            end = j
        body = strip_code("\n".join(lines[i:end + 1]), lang)
        branches = len(re.findall(lang["branches"], body)) if lang.get("branches") else 0
        out.append({"name": m.group(2), "line": i + 1, "lines": end - i + 1, "complexity": 1 + branches})
    return out


def lang_analyze(lang, root, rels, texts, fileset):
    """The graph, the functions, the test cases and the entries of a language, by its data."""
    marker = lang.get("path", {}).get("root_marker")
    roots = sorted((f.rsplit("/", 1)[0] if "/" in f else "") for f in fileset
                   if marker and f.rsplit("/", 1)[-1] == marker)
    res_root = roots[0] if roots else ""
    names = {}
    for rel in rels:
        for pat in lang.get("declare", ()):
            for n in re.findall(pat, texts[rel]):
                names.setdefault(n, []).append(rel)
    for n, f in autoloads(lang, root, fileset, res_root).items():
        names.setdefault(n, []).append(f)
    # a name right after a dot is a member of something else (Variant.Type), never the class (F46)
    name_re = re.compile(r"(?<![.\w])(" + "|".join(sorted(map(re.escape, names), key=len, reverse=True)) + r")\b") if names else None
    edges, funcs, cases = defaultdict(set), [], 0
    for rel in rels:
        text = texts[rel]
        c = lang.get("comment")
        raw = "\n".join(l for l in text.splitlines() if not (c and l.lstrip().startswith(c)))
        for pat in lang.get("refer_path", ()):
            for spec in re.findall(pat, raw):
                dst = resolve_path(spec, rel, lang, fileset, res_root)
                if dst and dst != rel and dst in texts:
                    edges[rel].add(dst)
        if name_re:
            for n in set(name_re.findall(strip_code(text, lang))):
                # homonyms: it prefers the one of the same root as the file that uses it
                dst = max(names[n], key=lambda d: len(os.path.commonprefix([d, rel])))
                if dst != rel and dst in texts:
                    edges[rel].add(dst)
        for f in functions(text, lang):
            funcs.append({**f, "file": rel})
        if lang.get("test_case"):
            cases += len(re.findall(lang["test_case"], text))
    entries = set()
    rule = lang.get("entry_refs")
    if rule:
        for f in fileset:
            if os.path.splitext(f)[1] in rule["extensions"]:
                for spec in re.findall(rule["pattern"], read_text(os.path.join(root, f)) or ""):
                    dst = resolve_path(spec, f, lang, fileset, res_root)
                    if dst:
                        entries.add(dst)
    return {"edges": edges, "funcs": funcs, "test_cases": cases, "entries": entries}


# ----------------------------------------------------------------------------- graph

def tarjan(nodes, edges):
    index, low, on, stack, out, counter = {}, {}, set(), [], [], [0]
    sys.setrecursionlimit(max(10000, len(nodes) * 4))

    def strong(v):
        index[v] = low[v] = counter[0]
        counter[0] += 1
        stack.append(v)
        on.add(v)
        for w in sorted(edges.get(v, ())):
            if w not in index:
                strong(w)
                low[v] = min(low[v], low[w])
            elif w in on:
                low[v] = min(low[v], index[w])
        if low[v] == index[v]:
            comp = []
            while True:
                w = stack.pop()
                on.discard(w)
                comp.append(w)
                if w == v:
                    break
            out.append(sorted(comp))

    for v in sorted(nodes):
        if v not in index:
            strong(v)
    return out


def reach(v, edges):
    seen, todo = set(), list(edges.get(v, ()))
    while todo:
        w = todo.pop()
        if w not in seen and w != v:
            seen.add(w)
            todo.extend(edges.get(w, ()))
    return seen


def levels(nodes, edges):
    """Lakos's levels over the DAG of components: level 0 depends on nobody."""
    sccs = tarjan(nodes, edges)
    comp_of = {v: i for i, c in enumerate(sccs) for v in c}
    cedges = defaultdict(set)
    for v in nodes:
        for w in edges.get(v, ()):
            if comp_of[v] != comp_of[w]:
                cedges[comp_of[v]].add(comp_of[w])
    memo = {}

    def lvl(c):
        if c not in memo:
            memo[c] = 0
            memo[c] = 1 + max((lvl(d) for d in cedges[c]), default=-1)
        return memo[c]

    out = defaultdict(list)
    for i, c in enumerate(sccs):
        out[lvl(i)].extend(c)
    return {k: sorted(v) for k, v in sorted(out.items())}


def package_of(rel):
    d = os.path.dirname(rel)
    return d if d else "."


# ----------------------------------------------------------------------------- layers

def read_toml(path):
    """tomllib from Python 3.11; on 3.10, the little TOML a layers file uses: `key = [...]` (an array may
    span lines), `key = "text"`, `[section]` and comments."""
    try:
        import tomllib
    except ImportError:
        tomllib = None
    if tomllib:
        with open(path, "rb") as f:
            return tomllib.load(f)
    import ast
    data, table, key, buf = {}, None, None, ""
    with open(path, encoding="utf-8") as f:
        for raw in f:
            line = re.sub(r"\s+#[^\"']*$|^\s*#.*$", "", raw).strip()
            if key:
                buf += " " + line
            elif re.fullmatch(r"\[[\w.-]+\]", line):
                table = data.setdefault(line[1:-1], {})
                continue
            elif "=" in line:
                key, _, buf = (s.strip() for s in line.partition("="))
                key = key.strip('"')
            else:
                continue
            if buf.count("[") == buf.count("]"):
                (data if table is None else table)[key] = ast.literal_eval(buf.replace("true", "True").replace("false", "False"))
                key, buf = None, ""
    return data


def load_layers(path):
    data = read_toml(path)
    order = data.get("order") or []
    globs = data.get("layers") or {}
    missing = [o for o in order if o not in globs]
    if missing:
        raise ValueError(f"layers with no pattern in [layers]: {missing}")
    return order, {k: [g.replace("\\", "/") for g in v] for k, v in globs.items()}


def layer_of(rel, order, globs):
    for name in order:
        for g in globs[name]:
            if fnmatch.fnmatch(rel, g) or (g.endswith("/**") and rel.startswith(g[:-3] + "/")):
                return name
    return None


# ----------------------------------------------------------------------------- duplication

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


# ----------------------------------------------------------------------------- git

def git_history(root, files, top, code=None):
    if not os.path.isdir(os.path.join(root, ".git")):
        return {"available": False, "reason": "not a git repository"}
    head = subprocess.run(["git", "-C", root, "rev-parse", "--verify", "-q", "HEAD"], capture_output=True)
    if head.returncode != 0:
        return {"available": True, "commits": 0}
    try:
        r = subprocess.run(["git", "-C", root, "log", "--no-merges", "--numstat", "--format=@@%H %ct"],
                           capture_output=True, check=True)
    except (OSError, subprocess.CalledProcessError) as e:
        return {"available": False, "reason": f"git log failed: {e}"}
    commits, cur = [], None
    for line in r.stdout.decode("utf-8", "replace").splitlines():
        if line.startswith("@@"):
            h, ts = line[2:].split()
            cur = {"ts": int(ts), "files": []}
            commits.append(cur)
        elif line.strip() and cur is not None:
            parts = line.split("\t")
            if len(parts) == 3:
                path = parts[2]
                if "=>" in path:  # a rename: it keeps the destination
                    path = re.sub(r"\{[^}]*=> ([^}]*)\}", r"\1", path)
                    path = path.split(" => ")[-1]
                add = int(parts[0]) if parts[0].isdigit() else 0
                rem = int(parts[1]) if parts[1].isdigit() else 0
                cur["files"].append((path.replace("//", "/"), add + rem))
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
        cross += len({package_of(f) for f in fs}) > 1
        for a in range(len(fs)):
            for b in range(a + 1, len(fs)):
                pairs[(fs[a], fs[b])] += 1
    cochange = []
    for (a, b), n in pairs.items():
        degree = n / min(changes[a], changes[b])
        if n >= 3 and degree >= 0.5:
            cochange.append({"a": a, "b": b, "co_changes": n, "degree": round(degree, 2),
                             "same_package": package_of(a) == package_of(b)})
    cochange.sort(key=lambda x: (-x["co_changes"], -x["degree"]))
    first, last = min(c["ts"] for c in commits), max(c["ts"] for c in commits)
    coupling = []
    for (a, b), n in co.items():
        if n >= 3:
            degree = n / min(changes[a], changes[b])
            if degree >= 0.5 and package_of(a) != package_of(b):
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
        "cochange_pairs": len(cochange),
        "cochange_code": cochange[:top],
    }


def coverage_xml(root):
    for cand in ("coverage.xml", "reports/coverage.xml", "build/coverage.xml"):
        p = os.path.join(root, cand)
        if os.path.isfile(p):
            try:
                tree = ET.parse(p).getroot()
            except ET.ParseError:
                continue
            files = []
            for c in tree.iter("class"):
                fn = (c.get("filename") or "").replace("\\", "/")
                files.append({"file": fn, "line_rate": float(c.get("line-rate", 0))})
            files.sort(key=lambda x: x["line_rate"])
            return {"source": cand, "line_rate": float(tree.get("line-rate", 0)),
                    "branch_rate": float(tree.get("branch-rate", 0)), "lowest_files": files[:10]}
    return None


# ----------------------------------------------------------------------------- main

def complexity_excess(funcs):
    """C4 (T36): how far the functions go past McCabe's 10, summed. Splitting a function of 30 into three of
    9 takes 20 off it, where a count of the functions over 10 moves by one."""
    return sum(max(0, f["complexity"] - 10) for f in funcs)


def file_excess(tokens):
    """C5 (F54): how far the source files go past 4k tokens, summed. Splitting a file of 19k into 14k and 5k
    takes 4k off it, where the count of the files over 4k went up by one."""
    return sum(max(0, t - 4000) for t in tokens)


# ----------------------------------------------------------------------------- the board and its machines

BLOCKS = ("requirement", "code", "tests")  # the three parts of a canon
GIVEN = ("root", "layers_path", "top", "use_git")  # what `analyze` puts on the board before any machine runs
MACHINES = []


def machine(*writes, block=BLOCKS):
    """A step of `analyze` (T35). It reads the entries of the board named by its parameters and returns the
    entries it declares here, no more and no fewer. `block`: the parts of the canon it measures."""
    def register(fn):
        reads = fn.__code__.co_varnames[:fn.__code__.co_argcount]
        MACHINES.append({"name": fn.__name__, "run": fn, "reads": reads, "writes": writes, "block": tuple(block)})
        return fn
    return register


def pipeline(machines, given):
    """The machines in levels, by what each one declares: a machine comes after the ones that write what it
    reads, and those of one level do not depend on each other. Inside a level the order is that of the file, so
    the same machines always give the same order. Two machines writing one entry, or a read nobody writes, stop
    it before anything runs."""
    writer = {}
    for m in machines:
        for w in m["writes"]:
            if w in writer or w in given:
                raise ValueError(f"the board: '{w}' is written by {writer.get(w, 'the caller')} and by {m['name']}")
            writer[w] = m["name"]
    have, left, found = set(given), list(machines), []
    while left:
        ready = [m for m in left if have.issuperset(m["reads"])]
        if not ready:
            orphan = sorted({r for m in left for r in m["reads"]} - have - set(writer))
            raise ValueError("the board: " + (f"nobody writes {', '.join(orphan)}" if orphan else
                                              f"{', '.join(m['name'] for m in left)} wait for each other"))
        found.append(ready)
        have.update(w for m in ready for w in m["writes"])
        left = [m for m in left if m not in ready]
    return found


def run_machines(machines, board):
    """Runs the machines over the board, level by level, and holds each one to what it declared."""
    for level in pipeline(machines, board):
        for m in level:
            out = m["run"](*(board[r] for r in m["reads"]))
            if set(out) != set(m["writes"]):
                raise ValueError(f"the board: {m['name']} declared {sorted(m['writes'])} and wrote {sorted(out)}")
            board.update(out)
    return board


def show_pipeline(machines=None, given=GIVEN):
    """The pipeline as text, one machine per line: its level, its blocks, what it reads and what it writes."""
    out = []
    for n, level in enumerate(pipeline(MACHINES if machines is None else machines, given)):
        for m in level:
            out.append(f"{n}  {m['name']}  [{', '.join(m['block'])}]  {', '.join(m['reads'])} -> {', '.join(m['writes'])}")
    return "\n".join(out)


@machine("files", "languages", "info", "texts")
def read_files(root, use_git):
    """Every file of the repo: its kind, its lines and its tokens; the text of the code and of the tests."""
    files = list_files(root, use_git)
    languages = load_languages(root)
    info, texts = {}, {}
    for rel in files:
        kind = classify(rel, languages)
        text = read_text(os.path.join(root, rel))
        if text is None:
            info[rel] = {"kind": "binary", "lines": 0, "tokens": 0}
            continue
        lines = text.count("\n") + (1 if text and not text.endswith("\n") else 0)
        info[rel] = {"kind": kind, "lines": lines, "tokens": tokens(text)}
        if kind in ("source", "test"):
            texts[rel] = text
    return {"files": files, "languages": languages, "info": info, "texts": texts}


@machine("by_kind", "langs", "src_tokens")
def sizes(info):
    """The size of the canon by kind of file and by language, and the size of each code file."""
    by_kind = {}
    for d in info.values():
        k = by_kind.setdefault(d["kind"], {"files": 0, "lines": 0, "tokens": 0})
        k["files"] += 1
        k["lines"] += d["lines"]
        k["tokens"] += d["tokens"]
    for kind in ("source", "test", "spec", "doc"):  # the kinds the report always names, after the ones found
        by_kind.setdefault(kind, {"files": 0, "lines": 0, "tokens": 0})
    langs = Counter(os.path.splitext(r)[1] or r for r, d in info.items() if d["kind"] in ("source", "test"))
    return {"by_kind": by_kind, "langs": langs,
            "src_tokens": [d["tokens"] for d in info.values() if d["kind"] == "source"]}


@machine("py_files", "py_meta", "py_edges", "py_funcs", "classes", "parse_errors", block=("code", "tests"))
def python_graph(root, texts):
    """Who imports whom among the Python files, and the functions and the classes of each one."""
    py_files = [r for r in texts if r.endswith(".py")]
    modname = {rel: py_module_name(root, rel) for rel in py_files}
    index = defaultdict(list)
    for rel in py_files:
        index[modname[rel]].append(rel)
    meta, edges, funcs, classes, errors = {}, defaultdict(set), [], [], []
    for rel in py_files:
        a = py_analyze(texts[rel])
        if a is None:
            errors.append(rel)
            continue
        meta[rel] = a
        for imp in a["imports"]:
            for target in py_resolve(imp, modname[rel], rel.endswith("__init__.py"), index):
                # homonyms: it prefers the one of the same root as the importer
                dst = max(index[target], key=lambda c: len(os.path.commonprefix([c, rel])))
                if dst != rel:
                    edges[rel].add(dst)
        funcs += [{**f, "file": rel} for f in a["funcs"]]
        classes += [{**c, "file": rel} for c in a["classes"]]
    return {"py_files": py_files, "py_meta": meta, "py_edges": edges, "py_funcs": funcs, "classes": classes,
            "parse_errors": errors}


@machine("lang_used", "lang_cases", "lang_edges", "lang_funcs", "lang_files", "entries", "no_graph",
         block=("code", "tests"))
def language_graphs(root, files, languages, texts):
    """The same for each language read by data, and the code extensions that no language reads."""
    fileset = set(files)
    used, cases, edges, funcs, in_graph, entries = [], {}, defaultdict(set), [], set(), set()
    for lang in languages:
        rels = [r for r in texts if os.path.splitext(r)[1] in lang["extensions"]]
        if not rels:
            continue
        used.append(lang["name"])
        a = lang_analyze(lang, root, rels, texts, fileset)
        in_graph.update(rels)
        for v, ws in a["edges"].items():
            edges[v] |= ws
        funcs += a["funcs"]
        cases[lang["name"]] = a["test_cases"]
        entries |= a["entries"]
    known = PY_EXT | {e for l in languages for e in l["extensions"]}
    return {"lang_used": used, "lang_cases": cases, "lang_edges": edges, "lang_funcs": funcs, "lang_files": in_graph,
            "entries": entries, "no_graph": sorted({os.path.splitext(r)[1] for r in texts} - known)}


@machine("edges", "fn_all", "graph_files", block=("code", "tests"))
def whole_graph(py_meta, py_edges, py_funcs, lang_edges, lang_funcs, lang_files):
    """One graph of every language, and every function of it: Python first, then each language in its order."""
    edges = defaultdict(set)
    for part in (py_edges, lang_edges):
        for v, ws in part.items():
            edges[v] |= ws
    return {"edges": edges, "fn_all": py_funcs + lang_funcs, "graph_files": set(py_meta) | lang_files}


@machine("src_graph", "test_graph", "src_set", "sedges", block=("code", "tests"))
def source_graph(graph_files, edges, info):
    """The graph of the code alone: the tests leave it, and are kept apart for what they reach."""
    src_graph = sorted(r for r in graph_files if info[r]["kind"] == "source")
    src_set = set(src_graph)
    return {"src_graph": src_graph, "src_set": src_set,
            "test_graph": sorted(r for r in graph_files if info[r]["kind"] == "test"),
            "sedges": {v: {w for w in edges.get(v, ()) if w in src_set} for v in src_graph}}


@machine("ca", "modules", "closure_tokens", "propagation", "sccs", block=("code",))
def module_measures(src_graph, sedges, info):
    """Each module of the code: who depends on it, what is read to change it, and the cycles (C1, C3, C5)."""
    ca = Counter(w for ws in sedges.values() for w in ws)
    reach_count, closure_tokens, modules = {}, {}, []
    for v in src_graph:
        r = reach(v, sedges)
        reach_count[v] = len(r)
        closure_tokens[v] = info[v]["tokens"] + sum(info[w]["tokens"] for w in r)
    for v in src_graph:
        ce = len(sedges[v])
        modules.append({"file": v, "tokens": info[v]["tokens"], "ca": ca[v], "ce": ce,
                        "instability": round(ce / (ca[v] + ce), 2) if ca[v] + ce else None,
                        "closure_tokens": closure_tokens[v], "reach": reach_count[v]})
    n = len(src_graph)
    return {"ca": ca, "modules": modules, "closure_tokens": closure_tokens,
            "propagation": round(sum(reach_count.values()) / (n * n), 4) if n > 1 else 0,
            "sccs": [c for c in tarjan(src_graph, sedges) if len(c) > 1]}


@machine("pkgs", "pedges", "psccs", "sdp", "packages", block=("code",))
def package_measures(src_graph, sedges, info):
    """The same between the folders of the code: their cycles, and who depends on a less stable one (C2)."""
    pedges = defaultdict(set)
    pfiles = defaultdict(list)
    for v in src_graph:
        pfiles[package_of(v)].append(v)
    for v, ws in sedges.items():
        for w in ws:
            if package_of(v) != package_of(w):
                pedges[package_of(v)].add(package_of(w))
    pkgs = sorted(pfiles)
    pca = Counter(w for v in pkgs for w in pedges.get(v, ()))
    pinst = {p: (len(pedges.get(p, ())) / (pca[p] + len(pedges.get(p, ()))) if pca[p] + len(pedges.get(p, ())) else 0)
             for p in pkgs}
    sdp = [{"from": p, "to": q, "I_from": round(pinst[p], 2), "I_to": round(pinst[q], 2)}
           for p in pkgs for q in sorted(pedges.get(p, ())) if pinst[q] > pinst[p] + 0.25]
    packages = [{"package": p, "files": len(pfiles[p]), "tokens": sum(info[f]["tokens"] for f in pfiles[p]),
                 "ca": pca[p], "ce": len(pedges.get(p, ())), "instability": round(pinst[p], 2)} for p in pkgs]
    return {"pkgs": pkgs, "pedges": pedges, "psccs": [c for c in tarjan(pkgs, pedges) if len(c) > 1], "sdp": sdp,
            "packages": packages}


@machine("layers", block=("code",))
def layer_measures(root, layers_path, top, src_graph, sedges, pkgs, pedges):
    """The layers the author declared, and the imports that go against them; the levels the folders suggest."""
    layers = {"declared": False}
    if layers_path and os.path.isfile(layers_path):
        order, globs = load_layers(layers_path)
        rank = {k: i for i, k in enumerate(order)}
        lay = {v: layer_of(v, order, globs) for v in src_graph}
        viol = []
        for v, ws in sedges.items():
            for w in sorted(ws):
                if lay[v] and lay[w] and rank[lay[w]] > rank[lay[v]]:
                    viol.append({"from": v, "from_layer": lay[v], "to": w, "to_layer": lay[w]})
        counts = Counter(lay[v] or "(outside the layers)" for v in src_graph)
        layers = {"declared": True, "file": os.path.relpath(layers_path, root).replace("\\", "/"), "order": order,
                  "files_per_layer": dict(counts), "violations": len(viol), "violation_list": viol[:top * 3]}
    layers["inferred_package_levels"] = levels(pkgs, pedges)
    return {"layers": layers}


@machine("direct", "reached", block=("code", "tests"))
def test_reach(edges, sedges, texts, src_set, test_graph):
    """The code the tests reach: by an import, straight or through another module, or by running a script."""
    test_edges = {t: set(edges.get(t, ())) for t in test_graph}
    direct = set().union(*test_edges.values()) if test_edges else set()
    reached = set()
    for t in test_graph:
        reached |= reach(t, {**sedges, t: test_edges[t]})
    # a script the test runs by its path ("scripts" / "build.py") is reached too (F41)
    for f in src_set:
        named = re.compile(r"[\"'/]" + re.escape(f.rsplit("/", 1)[-1]) + r"[\"']")
        if any(named.search(texts.get(t, "")) for t in test_graph):
            reached |= {f} | reach(f, sedges)
    return {"direct": direct & src_set, "reached": reached & src_set}


@machine("tests", block=("code", "tests"))
def test_measures(root, top, info, by_kind, py_meta, lang_cases, src_set, test_graph, direct, reached):
    """The tests beside the code: how many, how large, and how much of the code they reach (C7)."""
    untested = sorted(src_set - reached, key=lambda f: (-info[f]["tokens"], f))
    n_tests = sum(py_meta[t]["tests"] for t in test_graph if t in py_meta)
    n_asserts = sum(py_meta[t]["asserts"] for t in test_graph if t in py_meta)
    src_tok = by_kind["source"]["tokens"]
    return {"tests": {
        "test_files": by_kind["test"]["files"],
        "test_tokens": by_kind["test"]["tokens"],
        "test_to_source_tokens": round(by_kind["test"]["tokens"] / src_tok, 2) if src_tok else None,
        "test_functions_py": n_tests,
        "asserts_per_test_py": round(n_asserts / n_tests, 2) if n_tests else None,
        "test_cases_js": lang_cases.get("javascript", 0),
        "test_cases_by_language": lang_cases,
        "source_modules_in_graph": len(src_set),
        "imported_directly_by_tests": len(direct),
        "reached_by_tests": len(reached),
        "reached_ratio": round(len(reached) / len(src_set), 2) if src_set else None,
        "untested_tokens": sum(info[f]["tokens"] for f in untested),
        "untested_largest": [{"file": f, "tokens": info[f]["tokens"]} for f in untested[:top]],
        "coverage_xml": coverage_xml(root),
    }}


@machine("dead", block=("code",))
def dead_code(src_graph, ca, entries, py_meta, direct, info):
    """The code nothing imports and that is no entry of the program: candidates, for a human to confirm (C8)."""
    dead = []
    for v in src_graph:
        stem = os.path.splitext(os.path.basename(v))[0]
        if ca[v] or v in entries or stem in ENTRY_STEMS or stem.startswith("__") or (v in py_meta and py_meta[v]["has_main"]):
            continue
        if "/" not in v and v.endswith(".py"):  # a top-level script is a likely entry point
            continue
        dead.append({"file": v, "tokens": info[v]["tokens"], "imported_by_tests": v in direct})
    return {"dead": sorted(dead, key=lambda d: -d["tokens"])}


def hotspots(changes, churn, fn_all, info, sources):
    """The code files by how much they change times how large they are, the hottest first."""
    maxc = {}
    for f in fn_all:
        maxc[f["file"]] = max(maxc.get(f["file"], 0), f["complexity"])
    spots = [{"file": f, "changes": changes[f], "churn_lines": churn[f], "tokens": info[f]["tokens"],
              "max_complexity": maxc.get(f), "score": changes[f] * info[f]["tokens"]} for f in sources if changes[f]]
    return sorted(spots, key=lambda h: (-h["score"], h["file"]))


@machine("hist")
def history(root, use_git, top, files, info, fn_all, src_set):
    """What git says: the commits, the files that change together and the code that changes most (C6)."""
    code_files = {r for r, d in info.items() if d["kind"] == "source"}
    hist = git_history(root, files, top, code_files) if use_git else {"available": False, "reason": "--no-git"}
    changes, churn = hist.pop("changes", None), hist.pop("churn", None)
    if hist.get("available") and hist.get("commits"):
        hist["files_changed_ever"] = sum(1 for f in files if changes[f])
        hist["hotspots"] = hotspots(changes, churn, fn_all, info, src_set | code_files)[:top]
    return {"hist": hist}


@machine("src_funcs", "function_view", block=("code",))
def function_measures(fn_all, classes, info, top):
    """The functions and the classes of the code: how long, and how many paths (C4)."""
    big_funcs = sorted(fn_all, key=lambda f: (-f["complexity"], -f["lines"]))
    src_funcs = [f for f in fn_all if info[f["file"]]["kind"] == "source"]
    return {"src_funcs": src_funcs, "function_view": {
        "count_source": len(src_funcs),
        "lines": dist([f["lines"] for f in src_funcs]),
        "complexity": dist([f["complexity"] for f in src_funcs]),
        "worst": [f for f in big_funcs if info[f["file"]]["kind"] == "source"][:top],
        "largest_classes": sorted((c for c in classes if info[c["file"]]["kind"] == "source"),
                                  key=lambda c: -c["lines"])[:top],
    }}


@machine("dup", block=("code",))
def duplicated_code(texts, info):
    """The stretches of code written more than once."""
    return {"dup": duplication({r: t for r, t in texts.items() if info[r]["kind"] == "source"})}


@machine("summary")
def summarize(info, by_kind, src_tokens, src_funcs, sccs, psccs, sdp, layers, propagation, closure_tokens, tests,
              dead, hist, dup):
    """The numbers the scoreboard reads, one per measure."""
    return {"summary": {
        "canon_tokens": sum(d["tokens"] for d in info.values() if d["kind"] in ("source", "test", "spec", "doc", "config")),
        "source_tokens": by_kind["source"]["tokens"],
        "test_tokens": by_kind["test"]["tokens"],
        "spec_doc_tokens": by_kind["spec"]["tokens"] + by_kind["doc"]["tokens"],
        "source_files": by_kind["source"]["files"],
        "file_tokens_p90": pct(src_tokens, 0.9),
        "file_tokens_max": max(src_tokens, default=0),
        "files_over_4k_tokens": sum(t > 4000 for t in src_tokens),
        "file_excess_over_4k_tokens": file_excess(src_tokens),
        "funcs_over_50_lines": sum(f["lines"] > 50 for f in src_funcs),
        "funcs_complexity_over_10": sum(f["complexity"] > 10 for f in src_funcs),
        "complexity_excess_over_10": complexity_excess(src_funcs),
        "module_cycles": len(sccs),
        "modules_in_cycles": sum(len(c) for c in sccs),
        "package_cycles": len(psccs),
        "sdp_violations": len(sdp),
        "layer_violations": layers.get("violations"),
        "propagation_cost": propagation,
        "closure_tokens_median": statistics.median(closure_tokens.values()) if closure_tokens else 0,
        "closure_tokens_p90": pct(list(closure_tokens.values()), 0.9),
        "closure_tokens_max": max(closure_tokens.values(), default=0),
        "reached_by_tests_ratio": tests["reached_ratio"],
        "coverage_line_rate": (tests["coverage_xml"] or {}).get("line_rate"),
        "duplication_ratio": dup["ratio"],
        "dead_candidates": len(dead),
        "commits": hist.get("commits"),
        "cochange_pairs": hist.get("cochange_pairs"),
        "cross_package_commit_ratio": hist.get("cross_package_commit_ratio"),
    }}


@machine("size")
def size_section(info, by_kind, langs, src_tokens, top):
    """The section of the report on size: by kind, by language, and the largest files."""
    largest = sorted(((r, d) for r, d in info.items() if d["kind"] in ("source", "test")), key=lambda x: -x[1]["tokens"])
    return {"size": {
        "by_kind": dict(by_kind),
        "languages": dict(langs.most_common()),
        "source_file_tokens": dist(src_tokens),
        "largest_files": [{"file": r, "kind": d["kind"], "lines": d["lines"], "tokens": d["tokens"]}
                          for r, d in largest[:top]],
    }}


@machine("graph", block=("code",))
def graph_section(py_files, lang_used, languages, no_graph, parse_errors, src_graph, sedges, propagation, sccs,
                  psccs, modules, packages, sdp, top):
    """The section of the report on the graph of the code."""
    return {"graph": {
        "languages_analyzed": sorted(({"python"} if py_files else set()) | set(lang_used)),
        "languages_without_graph": no_graph,
        "language_files": {l["name"]: l["source_file"] for l in languages if l["name"] in lang_used},
        "parse_errors": parse_errors,
        "source_modules": len(src_graph),
        "internal_edges": sum(len(v) for v in sedges.values()),
        "propagation_cost": propagation,
        "module_cycles": sccs[:top],
        "package_cycles": psccs[:top],
        "most_depended_on": sorted(modules, key=lambda m: -m["ca"])[:top],
        "most_dependent": sorted(modules, key=lambda m: -m["ce"])[:top],
        "largest_closures": sorted(modules, key=lambda m: -m["closure_tokens"])[:top],
        "packages": sorted(packages, key=lambda p: -p["tokens"])[:top * 2],
        "sdp_violations": sdp[:top],
    }}


@machine("report")
def report(root, summary, size, graph, layers, function_view, tests, dup, dead, hist, top):
    """The whole report, in the order it is written."""
    return {"report": {
        "schema": SCHEMA,
        "root": root,
        "name": os.path.basename(root),
        "generated_at": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
        "token_estimate": f"characters / {CHARS_PER_TOKEN}",
        "summary": summary,
        "size": size,
        "graph": graph,
        "layers": layers,
        "functions": function_view,
        "tests": tests,
        "duplication": dup,
        "dead_code_candidates": dead[:top],
        "history": hist,
    }}


def analyze(root, layers_path=None, top=10, use_git=True):
    """The measures of a repo as a canon: the machines above, run over one board in the order `pipeline` gives."""
    given = dict(zip(GIVEN, (os.path.abspath(root), layers_path, top, use_git)))
    return run_machines(MACHINES, given)["report"]


def history_line(data):
    s = data["summary"]
    return {"at": data["generated_at"], "schema": data["schema"], **s}


def keep_out_of_git(path):
    """What /canon writes under .flow/ (its reports, its history) is regenerated with one command: it stays
    out of git, through the clone's .git/info/exclude, so no tracked file changes. What the author writes
    there (layers.toml) stays in git. Returns the line excluded, if one was."""
    d, name = os.path.split(os.path.abspath(path))
    # git itself says where d is in the repo: its top has the links resolved and d may not (/tmp on a Mac)
    prefix = subprocess.run(["git", "-C", d, "rev-parse", "--show-prefix"], capture_output=True, encoding="utf-8")
    if prefix.returncode != 0:
        return None
    rel = (prefix.stdout.strip() + name).split("/")
    if len(rel) < 2 or rel[0] != ".flow":
        return None
    line = "/.flow/" + rel[1] + ("/" if len(rel) > 2 else "")
    if subprocess.run(["git", "-C", d, "check-ignore", "-q", name]).returncode == 0:
        return None
    gp = subprocess.run(["git", "-C", d, "rev-parse", "--git-path", "info/exclude"], capture_output=True, encoding="utf-8")
    exclude = os.path.join(d, gp.stdout.strip())
    os.makedirs(os.path.dirname(exclude), exist_ok=True)
    text = open(exclude, encoding="utf-8").read() if os.path.isfile(exclude) else ""
    with open(exclude, "a", encoding="utf-8") as f:
        f.write(("" if not text or text.endswith("\n") else "\n")
                + "# Flow's /canon: reports and history, written locally, never committed\n" + line + "\n")
    return line


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("root", nargs="?", default=".")
    p.add_argument("--layers", help="layers file (default: ROOT/.flow/layers.toml)")
    p.add_argument("--out", help="writes the JSON to this file (default: stdout)")
    p.add_argument("--history", help="appends one summary line to this .jsonl")
    p.add_argument("--top", type=int, default=10)
    p.add_argument("--no-git", action="store_true")
    p.add_argument("--pipeline", action="store_true", help="prints the machines in the order they run, and stops")
    a = p.parse_args(argv)
    if a.pipeline:
        print(show_pipeline())
        return 0
    layers = a.layers or os.path.join(a.root, ".flow", "layers.toml")
    data = analyze(a.root, layers, a.top, not a.no_git)
    text = json.dumps(data, ensure_ascii=False, indent=1, default=int)
    if a.out:
        os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
        with open(a.out, "w", encoding="utf-8") as f:
            f.write(text)
        keep_out_of_git(a.out)
    else:
        sys.stdout.reconfigure(encoding="utf-8")
        print(text)
    if a.history:
        os.makedirs(os.path.dirname(os.path.abspath(a.history)), exist_ok=True)
        with open(a.history, "a", encoding="utf-8") as f:
            f.write(json.dumps(history_line(data), ensure_ascii=False, default=int) + "\n")
        keep_out_of_git(a.history)
    return 0


if __name__ == "__main__":
    sys.exit(main())
