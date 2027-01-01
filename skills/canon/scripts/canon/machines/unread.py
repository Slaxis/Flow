"""The machine of what was not read (F249): where a link may be missing, the measures that do not know what they say."""
import os
import re
import statistics

from . import code, machine, tests
from ..stats import pct, zone


def followed(sccs, propagation, closure_tokens, reached, to_reach, dead):
    """The measures that follow the links, as the summary has them."""
    masses = list(closure_tokens.values())
    return {"module_cycles": len(sccs), "modules_in_cycles": sum(map(len, sccs)), "propagation_cost": propagation,
            "closure_tokens_median": statistics.median(masses) if masses else 0, "closure_tokens_p90": pct(masses, 0.9),
            "reached_by_tests_ratio": round(len(reached & to_reach) / len(to_reach), 2) if to_reach else None,
            "dead_candidates": len(dead)}


def may_join(page):
    """The links a page may have and nobody read: between a loose script and each of the others, both ways."""
    return {link for s in page.loose for o in page.scripts if o != s for link in ((s, o), (o, s))}


def folders_said(page, text):
    """The folders a code writes before the name of a page, each time it does: with no host, and no piece only known when it runs."""
    name = re.escape(page.file.rsplit("/", 1)[-1])
    for said in re.findall(rf"[\"'`]([^\"'`\s]*/|){name}[\"'`?#]", text):
        path = re.sub(r"^[a-z]+://[^/]*", "", said, flags=re.I)
        yield [x for x in path.split("/") if x not in ("", ".", "..") and not re.search(r"[{}$%:]", x)]


def opens(page, text):
    """Whether a code may open this page: of the pages of its name, the ones that share the most folders with what it writes;
    with no folder in common, any of them (a server may mount it elsewhere)."""
    def shared(file, said):
        return len(os.path.commonprefix([file.split("/")[-2::-1], said[::-1]]))
    return any(shared(page.file, said) == max(shared(f, said) for f in page.alike) for said in folders_said(page, text))


def may_run(page, tested, texts):
    """The scripts a test may reach unseen: all of a page it opens by its name, whatever it runs there; the loose ones, by a
    test of their language."""
    return {(t, s) for t in tested for s in (page.scripts if opens(page, texts.get(t, "")) else page.loose if t in page.tests else ())}


def with_links(edges, links, inside=None):
    """A graph with these links too; `inside`: only the ones from and to these files."""
    more = {v: set(ws) for v, ws in edges.items()}
    for a, b in links:
        if inside is None or a in inside and b in inside:
            more.setdefault(a, set()).add(b)
    return more


@machine("could_be", block=("code", "tests"))
def other_reading(pages, src_graph, src_set, edges, sedges, info, texts, test_graph, to_reach, entries, py_meta):
    """The measures of the links with every one there may be and was not read; none when every page was read whole."""
    links = set().union(*(may_join(p) | may_run(p, test_graph, texts) for p in pages))
    if not links:
        return {"could_be": None}
    inside = with_links(sedges, links, src_set)
    most = code.module_measures(src_graph, inside, info)
    net = tests.test_reach(with_links(edges, links), inside, texts, src_set, test_graph)
    dead = code.dead_code(src_graph, most["ca"], entries, py_meta, net["direct"], info)["dead"]
    return {"could_be": followed(most["sccs"], most["propagation"], most["closure_tokens"], net["reached"], to_reach, dead)}


@machine("unknown", "unread")
def unread(pages, could_be, test_graph, texts, to_reach, reached, propagation, closure_tokens, sccs, psccs, sdp, layers, dead,
           blind_spots, hist):
    """What the canon did not read, and the measures left unknown by it: the ones that would change zone with the links there
    may be, and a count of 0 they could raise. The others stand: code that no test can reach still reads red."""
    seen = followed(sccs, propagation, closure_tokens, reached, to_reach, dead)
    lost = [k for k in seen if could_be and zone(k, seen[k]) != zone(k, could_be[k])]
    said = []
    for page in pages:
        joins = may_join(page)
        if joins or may_run(page, test_graph, texts):
            said.append({"language": page.language, "file": page.file, "why": "scripts" if joins else "opened", "measures": lost})
    if any(s["why"] == "scripts" for s in said):
        zeros = {"package_cycles": len(psccs), "sdp_violations": len(sdp), "layer_violations": layers.get("violations")}
        lost += [k for k, n in zeros.items() if n == 0]
    if hist.get("refused"):
        said.append({"language": "git", "file": ".git", "why": "git", "reason": hist["reason"], "measures": ["cross_package_commit_ratio"]})
    return {"unknown": set(lost), "unread": blind_spots + said}
