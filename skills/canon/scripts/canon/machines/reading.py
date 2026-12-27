"""The machines that read the repo: its files, their sizes, and the graph of every language."""
import os
from collections import Counter, defaultdict

from . import machine
from ..files import list_files, read_text
from ..languages import PY_EXT, blind_spot, classify, lang_analyze, load_languages
from ..python import py_analyze, py_module_name, py_resolve
from ..stats import tokens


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


@machine("lang_used", "lang_cases", "lang_edges", "lang_funcs", "lang_files", "entries", "no_graph", "blind_spots",
         block=("code", "tests"))
def language_graphs(root, files, languages, texts):
    """The same for each language read by data, the code extensions that no language reads, and the
    file of links a language in use did not find."""
    fileset = set(files)
    used, cases, edges, funcs, in_graph, entries, blind = [], {}, defaultdict(set), [], set(), set(), []
    for lang in languages:
        rels = [r for r in texts if os.path.splitext(r)[1] in lang["extensions"]]
        if not rels:
            continue
        used.append(lang["name"])
        blind += filter(None, [blind_spot(lang, (texts[r] for r in rels), fileset)])
        a = lang_analyze(lang, root, rels, texts, fileset)
        in_graph.update(rels)
        for v, ws in a["edges"].items():
            edges[v] |= ws
        funcs += a["funcs"]
        cases[lang["name"]] = a["test_cases"]
        entries |= a["entries"]
    known = PY_EXT | {e for l in languages for e in l["extensions"]}
    return {"lang_used": used, "lang_cases": cases, "lang_edges": edges, "lang_funcs": funcs, "lang_files": in_graph,
            "entries": entries, "no_graph": sorted({os.path.splitext(r)[1] for r in texts} - known),
            "blind_spots": blind}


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
