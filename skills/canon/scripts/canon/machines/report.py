"""The machines that close the report: the summary of the score and the sections of the JSON."""
import datetime
import os
import statistics

from . import machine
from ..stats import CHARS_PER_TOKEN, complexity_excess, dist, file_excess, pct

SCHEMA = "canon-stats/0.1"


@machine("summary")
def summarize(info, by_kind, src_tokens, src_funcs, sccs, psccs, sdp, layers, propagation, closure_tokens, tests,
              dead, hist, dup, unknown):
    """The numbers the scoreboard reads, one per measure; none where what was not read could change what it says (F249)."""
    found = {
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
    }
    return {"summary": {k: None if k in unknown else x for k, x in found.items()}}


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
def graph_section(py_files, lang_used, languages, no_graph, unread, parse_errors, src_graph, sedges, summary, sccs,
                  psccs, modules, packages, sdp, top):
    """The section of the report on the graph of the code."""
    return {"graph": {
        "languages_analyzed": sorted(({"python"} if py_files else set()) | set(lang_used)),
        "languages_without_graph": no_graph,
        "blind_spots": unread,
        "language_files": {l["name"]: l["source_file"] for l in languages if l["name"] in lang_used},
        "parse_errors": parse_errors,
        "source_modules": len(src_graph),
        "internal_edges": sum(len(v) for v in sedges.values()),
        "propagation_cost": summary["propagation_cost"],
        "module_cycles": sccs[:top],
        "package_cycles": psccs[:top],
        "most_depended_on": sorted(modules, key=lambda m: -m["ca"])[:top],
        "most_dependent": sorted(modules, key=lambda m: -m["ce"])[:top],
        "largest_closures": sorted(modules, key=lambda m: -m["closure_tokens"])[:top],
        "packages": sorted(packages, key=lambda p: -p["tokens"])[:top * 2],
        "sdp_violations": sdp[:top],
    }}


@machine("report")
def report(root, summary, size, graph, layers, function_view, tests, dup, dead, objects, hist, top):
    """The whole report, in the order it is written; what the summary does not know, no section says."""
    layers = {**layers, **({"violations": summary["layer_violations"]} if layers["declared"] else {})}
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
        "tests": {**tests, "reached_ratio": summary["reached_by_tests_ratio"]},
        "duplication": dup,
        "dead_code_candidates": dead[:top],
        "objects": objects,
        "history": hist,
    }}
