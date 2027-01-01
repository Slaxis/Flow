"""The graph of who depends on whom: cycles, reach, levels, and the package of a file."""
import os
import sys
from collections import defaultdict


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
