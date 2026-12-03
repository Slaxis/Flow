"""Mede um repositório como canon (Flow). Só biblioteca padrão; não executa o código do repo.

Uso:
  python canon_stats.py [RAIZ] [--layers ARQ] [--out ARQ.json] [--history ARQ.jsonl] [--top N] [--no-git]

Saída: JSON com tamanho, grafo de dependências (Python e JS/TS), camadas, testes,
duplicação, código morto candidato e histórico git. Tokens são estimados (caracteres / 4).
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
import tomllib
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
GENERATED_NAMES = {
    "package-lock.json", "yarn.lock", "pnpm-lock.yaml", "poetry.lock", "uv.lock", "Pipfile.lock",
    "Cargo.lock", "composer.lock", "Gemfile.lock", "go.sum",
}
PY_EXT = {".py"}
JS_EXT = {".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs"}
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


# ----------------------------------------------------------------------------- arquivos

def list_files(root, use_git):
    """Arquivos do repo: `git ls-files` (respeita .gitignore) ou varredura com exclusões padrão."""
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


def is_test_path(rel):
    parts = rel.lower().split("/")
    name = parts[-1]
    if any(p in ("test", "tests", "__tests__", "spec", "specs", "testing") for p in parts[:-1]):
        return True
    return bool(re.match(r"(test_.*\.py|.*_test\.py|conftest\.py|.*\.(test|spec)\.[jt]sx?|.*_test\.go|.*Test\.java)$",
                         parts[-1] if name else ""))


def classify(rel):
    name = rel.rsplit("/", 1)[-1]
    ext = os.path.splitext(name)[1]
    if name in GENERATED_NAMES or name.endswith((".min.js", ".min.css", ".map")):
        return "generated"
    if ext in PY_EXT | JS_EXT | OTHER_CODE_EXT:
        # specs em JS/TS sob spec/ são testes; documentos sob spec/ são requisito
        return "test" if is_test_path(rel) else "source"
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
    """Nome de módulo pela regra do Python: sobe enquanto houver __init__.py."""
    parts = rel[:-3].split("/")
    if parts[-1] == "__init__":
        parts = parts[:-1]
    d = os.path.dirname(rel)
    pkg = []
    while d and os.path.isfile(os.path.join(root, d, "__init__.py")):
        pkg.insert(0, os.path.basename(d))
        d = os.path.dirname(d)
    if not d:  # a própria raiz pode ser um pacote (ex.: medir só src/meupacote)
        up = os.path.abspath(root)
        while os.path.isfile(os.path.join(up, "__init__.py")):
            pkg.insert(0, os.path.basename(up))
            up = os.path.dirname(up)
    stem = os.path.splitext(os.path.basename(rel))[0]
    if stem == "__init__":
        return ".".join(pkg) or os.path.basename(os.path.dirname(rel)) or stem
    return ".".join(pkg + [stem])


def complexity(node):
    """Complexidade ciclomática aproximada (McCabe) de uma função."""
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
    """Imports (nome, nível) e medidas de funções/classes de um arquivo Python."""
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
    """Resolve um import para módulos internos (lista de nomes)."""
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


# ----------------------------------------------------------------------------- JS/TS

JS_IMPORT_RE = re.compile(
    r"""(?:import\s+(?:[^'"]*?\s+from\s+)?|export\s+[^'"]*?\s+from\s+|require\(\s*|import\(\s*)['"]([^'"]+)['"]""")


def js_resolve(spec, rel, fileset):
    if not spec.startswith("."):
        return None
    base = os.path.normpath(os.path.join(os.path.dirname(rel), spec)).replace("\\", "/")
    stem, ext = os.path.splitext(base)
    cands = [base]
    if ext in (".js", ".jsx", ".mjs", ".cjs"):
        cands += [stem + e for e in (".ts", ".tsx")]
    cands += [base + e for e in sorted(JS_EXT)] + [base + "/index" + e for e in sorted(JS_EXT)]
    for c in cands:
        if c in fileset:
            return c
    return None


# ----------------------------------------------------------------------------- grafo

def tarjan(nodes, edges):
    index, low, on, stack, out, counter = {}, {}, set(), [], [], [0]
    sys.setrecursionlimit(max(10000, len(nodes) * 4))

    def strong(v):
        index[v] = low[v] = counter[0]
        counter[0] += 1
        stack.append(v)
        on.add(v)
        for w in edges.get(v, ()):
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
    """Níveis de Lakos sobre o DAG de componentes: nível 0 não depende de ninguém."""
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


# ----------------------------------------------------------------------------- camadas

def load_layers(path):
    with open(path, "rb") as f:
        data = tomllib.load(f)
    order = data.get("order") or []
    globs = data.get("layers") or {}
    missing = [o for o in order if o not in globs]
    if missing:
        raise ValueError(f"camadas sem padrão em [layers]: {missing}")
    return order, {k: [g.replace("\\", "/") for g in v] for k, v in globs.items()}


def layer_of(rel, order, globs):
    for name in order:
        for g in globs[name]:
            if fnmatch.fnmatch(rel, g) or (g.endswith("/**") and rel.startswith(g[:-3] + "/")):
                return name
    return None


# ----------------------------------------------------------------------------- duplicação

def duplication(texts):
    """Linhas de código em janelas de DUP_WINDOW linhas não triviais que aparecem em mais de um lugar."""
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

def git_history(root, files, top):
    if not os.path.isdir(os.path.join(root, ".git")):
        return {"available": False, "reason": "não é um repositório git"}
    head = subprocess.run(["git", "-C", root, "rev-parse", "--verify", "-q", "HEAD"], capture_output=True)
    if head.returncode != 0:
        return {"available": True, "commits": 0}
    try:
        r = subprocess.run(["git", "-C", root, "log", "--no-merges", "--numstat", "--format=@@%H %ct"],
                           capture_output=True, check=True)
    except (OSError, subprocess.CalledProcessError) as e:
        return {"available": False, "reason": f"git log falhou: {e}"}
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
                if "=>" in path:  # renomeação: fica com o destino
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
        if 2 <= len(fs) <= 30:  # commits gigantes (formatação, renomeação em massa) poluem o acoplamento
            for a in range(len(fs)):
                for b in range(a + 1, len(fs)):
                    co[(fs[a], fs[b])] += 1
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


# ----------------------------------------------------------------------------- principal

def analyze(root, layers_path=None, top=10, use_git=True):
    root = os.path.abspath(root)
    files = list_files(root, use_git)
    info = {}
    texts = {}
    for rel in files:
        kind = classify(rel)
        text = read_text(os.path.join(root, rel))
        if text is None:
            info[rel] = {"kind": "binary", "lines": 0, "tokens": 0}
            continue
        lines = text.count("\n") + (1 if text and not text.endswith("\n") else 0)
        info[rel] = {"kind": kind, "lines": lines, "tokens": tokens(text)}
        if kind in ("source", "test"):
            texts[rel] = text

    by_kind = defaultdict(lambda: {"files": 0, "lines": 0, "tokens": 0})
    for rel, d in info.items():
        k = by_kind[d["kind"]]
        k["files"] += 1
        k["lines"] += d["lines"]
        k["tokens"] += d["tokens"]
    langs = Counter(os.path.splitext(r)[1] or r for r, d in info.items() if d["kind"] in ("source", "test"))

    # ---- grafo de dependências internas
    edges = defaultdict(set)
    graph_files = set()
    py_meta, fn_all, cls_all = {}, [], []
    py_files = [r for r in texts if r.endswith(".py")]
    index = defaultdict(list)
    modname = {}
    for rel in py_files:
        m = py_module_name(root, rel)
        modname[rel] = m
        index[m].append(rel)
    parse_errors = []
    for rel in py_files:
        a = py_analyze(texts[rel])
        if a is None:
            parse_errors.append(rel)
            continue
        py_meta[rel] = a
        graph_files.add(rel)
        is_pkg = rel.endswith("__init__.py")
        for imp in a["imports"]:
            for target in py_resolve(imp, modname[rel], is_pkg, index):
                cands = index[target]
                # homônimos: prefere o da mesma raiz do importador
                dst = max(cands, key=lambda c: len(os.path.commonprefix([c, rel])))
                if dst != rel:
                    edges[rel].add(dst)
        for f in a["funcs"]:
            fn_all.append({**f, "file": rel})
        for c in a["classes"]:
            cls_all.append({**c, "file": rel})
    js_files = [r for r in texts if os.path.splitext(r)[1] in JS_EXT]
    fileset = set(files)
    for rel in js_files:
        graph_files.add(rel)
        for spec in JS_IMPORT_RE.findall(texts[rel]):
            dst = js_resolve(spec, rel, fileset)
            if dst and dst != rel and dst in texts:
                edges[rel].add(dst)

    src_graph = sorted(r for r in graph_files if info[r]["kind"] == "source")
    test_graph = sorted(r for r in graph_files if info[r]["kind"] == "test")
    src_set = set(src_graph)
    sedges = {v: {w for w in edges.get(v, ()) if w in src_set} for v in src_graph}

    ca = Counter()
    for v, ws in sedges.items():
        for w in ws:
            ca[w] += 1
    modules = []
    closure_tokens = {}
    reach_count = {}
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
    propagation = round(sum(reach_count.values()) / (n * n), 4) if n > 1 else 0
    sccs = [c for c in tarjan(src_graph, sedges) if len(c) > 1]

    # pacotes (diretórios)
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
    psccs = [c for c in tarjan(pkgs, pedges) if len(c) > 1]
    sdp = [{"from": p, "to": q, "I_from": round(pinst[p], 2), "I_to": round(pinst[q], 2)}
           for p in pkgs for q in sorted(pedges.get(p, ())) if pinst[q] > pinst[p] + 0.25]
    packages = [{"package": p, "files": len(pfiles[p]), "tokens": sum(info[f]["tokens"] for f in pfiles[p]),
                 "ca": pca[p], "ce": len(pedges.get(p, ())), "instability": round(pinst[p], 2)} for p in pkgs]

    # ---- camadas
    layers = {"declared": False}
    if layers_path and os.path.isfile(layers_path):
        order, globs = load_layers(layers_path)
        rank = {k: i for i, k in enumerate(order)}
        lay = {v: layer_of(v, order, globs) for v in src_graph}
        viol = []
        for v, ws in sedges.items():
            for w in ws:
                if lay[v] and lay[w] and rank[lay[w]] > rank[lay[v]]:
                    viol.append({"from": v, "from_layer": lay[v], "to": w, "to_layer": lay[w]})
        counts = Counter(lay[v] or "(fora das camadas)" for v in src_graph)
        layers = {"declared": True, "file": os.path.relpath(layers_path, root).replace("\\", "/"), "order": order,
                  "files_per_layer": dict(counts), "violations": len(viol), "violation_list": viol[:top * 3]}
    layers["inferred_package_levels"] = levels(pkgs, pedges)

    # ---- testes
    test_edges_all = {t: set(edges.get(t, ())) for t in test_graph}
    direct = set().union(*test_edges_all.values()) if test_edges_all else set()
    reached = set()
    for t in test_graph:
        reached |= reach(t, {**sedges, t: test_edges_all[t]})
    direct &= src_set
    reached &= src_set
    untested = sorted(src_set - reached, key=lambda f: -info[f]["tokens"])
    n_tests = sum(py_meta[t]["tests"] for t in test_graph if t in py_meta)
    n_asserts = sum(py_meta[t]["asserts"] for t in test_graph if t in py_meta)
    js_tests = sum(len(re.findall(r"\b(?:it|test)\s*\(", texts[t])) for t in test_graph if t in js_files)
    src_tok = by_kind["source"]["tokens"]
    tests = {
        "test_files": by_kind["test"]["files"],
        "test_tokens": by_kind["test"]["tokens"],
        "test_to_source_tokens": round(by_kind["test"]["tokens"] / src_tok, 2) if src_tok else None,
        "test_functions_py": n_tests,
        "asserts_per_test_py": round(n_asserts / n_tests, 2) if n_tests else None,
        "test_cases_js": js_tests,
        "source_modules_in_graph": len(src_set),
        "imported_directly_by_tests": len(direct),
        "reached_by_tests": len(reached),
        "reached_ratio": round(len(reached) / len(src_set), 2) if src_set else None,
        "untested_tokens": sum(info[f]["tokens"] for f in untested),
        "untested_largest": [{"file": f, "tokens": info[f]["tokens"]} for f in untested[:top]],
        "coverage_xml": coverage_xml(root),
    }

    # ---- código morto candidato
    dead = []
    for v in src_graph:
        stem = os.path.splitext(os.path.basename(v))[0]
        if ca[v] or stem in ENTRY_STEMS or stem.startswith("__") or (v in py_meta and py_meta[v]["has_main"]):
            continue
        if "/" not in v and v.endswith(".py"):  # script de topo é provável ponto de entrada
            continue
        dead.append({"file": v, "tokens": info[v]["tokens"], "imported_by_tests": v in direct})
    dead.sort(key=lambda d: -d["tokens"])

    # ---- histórico
    hist = git_history(root, files, top) if use_git else {"available": False, "reason": "--no-git"}
    hotspots = []
    if hist.get("available") and hist.get("commits"):
        changes, churn = hist.pop("changes"), hist.pop("churn")
        maxc = {}
        for f in fn_all:
            maxc[f["file"]] = max(maxc.get(f["file"], 0), f["complexity"])
        for f in src_set | set(r for r, d in info.items() if d["kind"] == "source"):
            if changes[f]:
                hotspots.append({"file": f, "changes": changes[f], "churn_lines": churn[f],
                                 "tokens": info[f]["tokens"], "max_complexity": maxc.get(f),
                                 "score": changes[f] * info[f]["tokens"]})
        hotspots.sort(key=lambda h: -h["score"])
        hist["files_changed_ever"] = sum(1 for f in files if changes[f])
        hist["hotspots"] = hotspots[:top]
    else:
        hist.pop("changes", None)
        hist.pop("churn", None)

    # ---- funções e classes
    big_funcs = sorted(fn_all, key=lambda f: (-f["complexity"], -f["lines"]))
    src_funcs = [f for f in fn_all if info[f["file"]]["kind"] == "source"]
    src_tokens = [d["tokens"] for d in info.values() if d["kind"] == "source"]
    largest = sorted(((r, d) for r, d in info.items() if d["kind"] in ("source", "test")), key=lambda x: -x[1]["tokens"])

    canon_tokens = sum(d["tokens"] for d in info.values() if d["kind"] in ("source", "test", "spec", "doc", "config"))
    summary = {
        "canon_tokens": canon_tokens,
        "source_tokens": src_tok,
        "test_tokens": by_kind["test"]["tokens"],
        "spec_doc_tokens": by_kind["spec"]["tokens"] + by_kind["doc"]["tokens"],
        "source_files": by_kind["source"]["files"],
        "file_tokens_p90": pct(src_tokens, 0.9),
        "file_tokens_max": max(src_tokens, default=0),
        "files_over_4k_tokens": sum(t > 4000 for t in src_tokens),
        "funcs_over_50_lines": sum(f["lines"] > 50 for f in src_funcs),
        "funcs_complexity_over_10": sum(f["complexity"] > 10 for f in src_funcs),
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
        "duplication_ratio": None,
        "dead_candidates": len(dead),
        "commits": hist.get("commits"),
    }
    dup = duplication({r: t for r, t in texts.items() if info[r]["kind"] == "source"})
    summary["duplication_ratio"] = dup["ratio"]

    return {
        "schema": SCHEMA,
        "root": root,
        "name": os.path.basename(root),
        "generated_at": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
        "token_estimate": f"caracteres / {CHARS_PER_TOKEN}",
        "summary": summary,
        "size": {
            "by_kind": dict(by_kind),
            "languages": dict(langs.most_common()),
            "source_file_tokens": dist(src_tokens),
            "largest_files": [{"file": r, "kind": d["kind"], "lines": d["lines"], "tokens": d["tokens"]}
                              for r, d in largest[:top]],
        },
        "graph": {
            "languages_analyzed": sorted({"python"} if py_files else set()) + (["js/ts"] if js_files else []),
            "parse_errors": parse_errors,
            "source_modules": n,
            "internal_edges": sum(len(v) for v in sedges.values()),
            "propagation_cost": propagation,
            "module_cycles": sccs[:top],
            "package_cycles": psccs[:top],
            "most_depended_on": sorted(modules, key=lambda m: -m["ca"])[:top],
            "most_dependent": sorted(modules, key=lambda m: -m["ce"])[:top],
            "largest_closures": sorted(modules, key=lambda m: -m["closure_tokens"])[:top],
            "packages": sorted(packages, key=lambda p: -p["tokens"])[:top * 2],
            "sdp_violations": sdp[:top],
        },
        "layers": layers,
        "functions": {
            "count_source": len(src_funcs),
            "lines": dist([f["lines"] for f in src_funcs]),
            "complexity": dist([f["complexity"] for f in src_funcs]),
            "worst": [f for f in big_funcs if info[f["file"]]["kind"] == "source"][:top],
            "largest_classes": sorted((c for c in cls_all if info[c["file"]]["kind"] == "source"),
                                      key=lambda c: -c["lines"])[:top],
        },
        "tests": tests,
        "duplication": dup,
        "dead_code_candidates": dead[:top],
        "history": hist,
    }


def history_line(data):
    s = data["summary"]
    return {"at": data["generated_at"], "schema": data["schema"], **s}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("root", nargs="?", default=".")
    p.add_argument("--layers", help="arquivo de camadas (padrão: RAIZ/.flow/layers.toml)")
    p.add_argument("--out", help="grava o JSON neste arquivo (padrão: stdout)")
    p.add_argument("--history", help="acrescenta uma linha de resumo neste .jsonl")
    p.add_argument("--top", type=int, default=10)
    p.add_argument("--no-git", action="store_true")
    a = p.parse_args(argv)
    layers = a.layers or os.path.join(a.root, ".flow", "layers.toml")
    data = analyze(a.root, layers, a.top, not a.no_git)
    text = json.dumps(data, ensure_ascii=False, indent=1, default=int)
    if a.out:
        os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
        with open(a.out, "w", encoding="utf-8") as f:
            f.write(text)
    else:
        sys.stdout.reconfigure(encoding="utf-8")
        print(text)
    if a.history:
        os.makedirs(os.path.dirname(os.path.abspath(a.history)), exist_ok=True)
        with open(a.history, "a", encoding="utf-8") as f:
            f.write(json.dumps(history_line(data), ensure_ascii=False, default=int) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
