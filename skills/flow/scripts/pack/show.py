"""One pack opened (F233): the graph of its features and the story it has in the plan, for the author to look before typing the
command that builds it. It builds and writes nothing."""
from __future__ import annotations

from pack import table
from pack.blocks import needs_of
from pack.packview import graph, plain_name, short_name
from pack.run import free, release_of, typed_packs
from project.releases import open_rows
from project.track import BUILT
from sources.lang import T

STORY = ("what", "first", "end", "test")


def show(p, now, typed: str, requests: dict) -> tuple[list[str], str | None]:
    """The screen of the pack typed, and what to type after it; None when the plan is what says it."""
    packs = typed_packs(p, now, typed, requests)
    if len(packs) != 1:
        raise ValueError(T("show.single"))
    k = packs[0]
    release = release_of(now, k)
    rows = table.lines(p, now, {"name": release, "packs": next((r["packs"] for r in open_rows(now) if r["name"] == release), [k])}, requests)
    row = next(r for r in rows if r["id"] == k)
    return _view(now, k, row, release), _then(now, row, rows, requests)


def _view(now, k: str, row: dict, release: str) -> list[str]:
    name = f"{row['icon']} {plain_name(now['all_packs'][k]['name'])} ({k})".strip()
    where = f" · {release}" if release else ""
    story = now.stories.get(k, {})
    told = [f"- {T('pack.' + field, text=story[field])}" for field in STORY if story.get(field)]
    waits = T("show.waits", what="; ".join(row["waits"])) if row["waits"] else ""
    return [f"### {name}{where}", "", f"{T('table.' + row['state'])} · {T('show.built', built=row['built'], n=row['all'])}{waits}",
            *(["", "```", *_features(now, k), "```"] if row["all"] else []), "", *(told or [T("show.no_story")])]


def _features(now, k: str) -> list[str]:
    """The features by their names, each with what is built and what it waits for inside the pack. An id the backlog lost is left out."""
    ids = _ordered(now, now.planned([i for i in now["all_packs"][k]["features"] if i in now["state"]]))
    after = {i: [n for n, d in enumerate(ids[:at], 1) if d in needs_of(now, i)] for at, i in enumerate(ids)}
    return graph([{"n": n, "id": i, "after": after[i], "needs": after[i], "name": short_name(now["names"].get(i) or now["titles"].get(i, i)),
                   "icon": "✅" if now["state"][i] in BUILT else "🔨" if now["state"][i] == "doing" else "⬜"} for n, i in enumerate(ids, 1)],
                 lambda b: f"{b['icon']} {b['name']} ({b['id']})")


def _ordered(now, ids: list[str]) -> list[str]:
    """Each after what it waits for, built or not. In a circle, the order of the row."""
    out: list[str] = []
    while left := [i for i in ids if i not in out]:
        out.append(next((i for i in left if not set(needs_of(now, i)) & set(left) - {i}), left[0]))
    return out


def _then(now, row: dict, rows: list[dict], requests: dict) -> str | None:
    if free(now, row["id"], requests):
        return f"👉 `/pack {row['id']}` {T('show.builds')}"
    return table.suggestion([row] if row["state"] == "empty" else rows)
