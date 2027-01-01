"""The machines of the tests: what they reach in the code, and how many there are."""
import os
import re
import xml.etree.ElementTree as ET

from . import machine
from ..graph import reach
from ..languages import lang_of, strip_code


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


@machine("to_reach", block=("code", "tests"))
def owing_a_test(src_set, py_meta, texts, languages):
    """The code files the tests must reach: one with nothing but its docstring or comments has nothing to test (F253)."""
    def has_code(f):
        return py_meta[f]["has_code"] if f in py_meta else \
            bool(re.sub(r'""|[\s;]', "", strip_code(texts[f], lang_of(f, languages))))
    return {"to_reach": {f for f in src_set if has_code(f)}}


@machine("tests", block=("code", "tests"))
def test_measures(root, top, info, by_kind, py_meta, lang_cases, to_reach, test_graph, direct, reached):
    """The tests beside the code: how many, how large, and how much of the code they reach (C7)."""
    direct, reached = direct & to_reach, reached & to_reach
    untested = sorted(to_reach - reached, key=lambda f: (-info[f]["tokens"], f))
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
        "source_modules_in_graph": len(to_reach),
        "imported_directly_by_tests": len(direct),
        "reached_by_tests": len(reached),
        "reached_ratio": round(len(reached) / len(to_reach), 2) if to_reach else None,
        "untested_tokens": sum(info[f]["tokens"] for f in untested),
        "untested_largest": [{"file": f, "tokens": info[f]["tokens"]} for f in untested[:top]],
        "coverage_xml": coverage_xml(root),
    }}
