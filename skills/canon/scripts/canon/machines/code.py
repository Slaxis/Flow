"""The machines of the code: modules, packages, layers, functions, dead code and repeated lines."""
import os
from collections import Counter, defaultdict

from . import machine
from ..files import duplication
from ..graph import levels, package_of, reach, tarjan
from ..layers import layer_of, load_layers
from ..stats import dist

ENTRY_STEMS = {"__main__", "main", "cli", "app", "manage", "wsgi", "asgi", "conftest", "setup",
               "server", "index", "run", "settings", "config", "noxfile", "tasks", "fabfile"}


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


RUNS = {"main", "__main__"}  # the file a program starts at, when no `if __name__ == "__main__"` says it


@machine("program_of", block=("code",))
def programs(src_graph, sedges, py_meta):
    """The program each file is of (T103): a file that runs, and what it reaches by its imports in its folder and below, are one
    program, and its folders are the parts of it. A script that imports nothing gathers nothing."""
    found = {}
    for v in src_graph:
        if os.path.splitext(os.path.basename(v))[0] not in RUNS and not (v in py_meta and py_meta[v]["has_main"]):
            continue
        home = package_of(v)
        for w in {v} | {w for w in reach(v, sedges) if home == "." or w.startswith(home + "/")}:
            found[w] = min(found.get(w, home), home, key=lambda d: (d != ".", len(d)))  # the program that holds the other
    return {"program_of": found}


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
