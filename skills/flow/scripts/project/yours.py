"""What only the author can finish (F259): an account, a publication, a payment. The plan says it with a ✋ in the cell of dependencies, and after
it, up to the end of the cell, what it waits for (`F6, ✋ publish the folder on a site`). While the ✋ is there the item is not done, whatever its state or
the version of its release says: nobody builds it, and it holds no release. Nothing is worked out from the words of an item."""
from __future__ import annotations

import re

from project.track import BUILT
from sources.lang import T

WAITS = re.compile(r"✋[\U0001F3FB-\U0001F3FF\uFE0F]*\s*(.*)", re.DOTALL)
ID = re.compile(r"\b[A-Z]+\d+[a-z]?\b")
MOST = 3  # of them in a line; the rest is a number


def of(deps: dict[str, str], hand: set[str]) -> dict[str, str]:
    """Each one with what it waits for; the hand test is the author's in its own way."""
    return {i: found[1].strip() for i, cell in deps.items() if i not in hand and (found := WAITS.search(cell))}


def _needs(now, i: str) -> set[str]:
    return set(ID.findall(WAITS.sub("", now["deps"].get(i, ""))))


def behind(now) -> set[str]:
    """What is not built and waits for one of them, or for another that does."""
    out = set(now.yours)
    while more := {i for i, s in now["state"].items() if s not in BUILT and i not in out and _needs(now, i) & out}:
        out |= more
    return out - set(now.yours)


def _ready(now, i: str) -> bool:
    """What it needs is built, and no request it waits for is open. One that waits for the hand test needs the rest approved: closed in a version."""
    needs = _needs(now, i)
    if needs & {r["id"] for r in now["requests"] if not r["closed"]}:
        return False
    if not needs & now.project.hand:
        return all(now["state"].get(d, BUILT[0]) in BUILT for d in needs)
    rest = [d for d in needs - now.project.hand if d in now["state"]]
    return all(d in now["closed_in"] for d in rest) and bool(now["closed_in"])


def said(now) -> str:
    """The ones the author can do now, in their words. Empty when there is none."""
    ready = [i for i in now.yours if i in now["state"] and _ready(now, i)]
    words = [(now.yours[i] or now["names"].get(i) or i) + ("" if now.project.result_only else f" ({i})") for i in ready]
    return "; ".join(words[:MOST]) + (f" +{len(words) - MOST}" if len(words) > MOST else "")


def line(now) -> str:
    return T("header.yours", what=what) if (what := said(now)) else ""
