"""The open releases as the roadmap writes them, and the packs each one took (F231). A pack is a row of the plan, and its id is
of that row only: what a release took stays as it is until it closes."""
from __future__ import annotations

import re
import unicodedata

from project.plan import Plan, is_open

WORDS = ("new", "yes")  # what `/pack` takes for itself, and no release is called by
LETTER = re.compile(r"[A-C]|P\d+", re.IGNORECASE)  # a pipeline, or a pack


def folded(name: str) -> str:
    """A name as people compare it: no accent, no case, one space."""
    plain = unicodedata.normalize("NFKD", " ".join(name.split()))
    return "".join(c for c in plain if not unicodedata.combining(c)).casefold()


def open_rows(now: Plan) -> list[dict]:
    """The open releases in the order of the roadmap, each with the packs of it that the plan has."""
    return [{**r, "packs": [k for k in r["packs"] if k in now["all_packs"]]} for r in now.rows if is_open(r["name"])]


def named(now: Plan, name: str) -> dict | None:
    return next((r for r in open_rows(now) if folded(r["name"]) == folded(name)), None)


def of_pack(now: Plan, k: str) -> set[str]:
    """The releases a pack is of: the one its row says, where a dash says none, and those whose row names it."""
    return {now["all_packs"][k]["release"].strip("—- "), *(r["name"] for r in now.rows if k in r["packs"])} - {""}


def uncut(now: Plan) -> dict | None:
    """The open release that has a name and no pack yet: the next cut is its own."""
    return next((r for r in open_rows(now) if not r["packs"]), None)


def taken(now: Plan) -> set[str]:
    """The features of the packs an open release took: no other cut touches them."""
    return {f for r in open_rows(now) for k in r["packs"] for f in now["all_packs"][k]["features"]}
