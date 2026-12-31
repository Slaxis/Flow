"""The table of a release (F232): its packs are the lines, each with its state, what the author gets, how much is built and what it
waits for. It is drawn here and nowhere else, so every screen shows the same one."""
from __future__ import annotations

from pack import forecast
from pack.blocks import before, needs_of
from pack.cut import open_of
from pack.packview import NAME, call, known, plain_name
from pack.run import free, next_step
from project.plan import PACK
from project.releases import folded, open_rows
from project.track import BUILT
from sources.lang import T

MOST = 3  # names in a cell or a line; the rest is a number


def current(now) -> dict | None:
    """The release being built: the first open one with something left; with none, the first that has packs."""
    rows = [r for r in open_rows(now) if r["packs"]]
    return next((r for r in rows if any(_left(now, k) for k in r["packs"])), rows[0] if rows else None)


def _left(now, k: str) -> bool:
    return bool(open_of(now, k)) or not now["all_packs"][k]["features"]


def lines(p, now, release: dict, requests: dict) -> list[dict]:
    """The packs in the order of the release, each with its state: `done`, `doing`, `next`, `waiting` or `empty`."""
    out = [_line(now, k, release, requests) for k in release["packs"]]
    if not any(line["state"] == "doing" for line in out):  # what is underway is finished before anything starts
        coming = _coming(p, now, release, requests)
        out = [{**line, "state": "next", "waits": []} if line["id"] in coming else line for line in out]
    return out


def _coming(p, now, release: dict, requests: dict) -> list[str]:
    """The lines to build now: the step of the pipeline the author follows, when all of it is free; else the first free pack."""
    step = [b["id"] for b in next_step(now, forecast.of(p, release["name"]))]
    if step and all(k in release["packs"] and free(now, k, requests) for k in step):
        return step
    return [k for k in release["packs"] if free(now, k, requests)][:1]


def _line(now, k: str, release: dict, requests: dict) -> dict:
    mine = now.planned([f for f in now["all_packs"][k]["features"] if f in now["state"]])
    left = open_of(now, k)
    doing = any(now["state"].get(i) == "doing" for i in left)
    state = "empty" if not now["all_packs"][k]["features"] else "done" if not left else "doing" if doing else "waiting"
    return {**known(now, k), "name": plain_name(now["all_packs"][k]["name"]), "state": state, "built": len(mine) - sum(i in left for i in mine), "all": len(mine), "gets": _gets(now, k, mine),
            "waits": _waits(now, left, release, requests) if state == "waiting" else []}


def _gets(now, k: str, mine: list[str]) -> str:
    """What the author has when it is over, from its story; a pack with none says the names of its features."""
    if end := now.stories.get(k, {}).get("end"):
        return end
    names = [_name(now, i) for i in mine]
    return _some(names)


def _some(names: list[str], by: str = "; ") -> str:
    return by.join(names[:MOST]) + (f" +{len(names) - MOST}" if len(names) > MOST else "")


def _name(now, i: str) -> str:
    """Its title in the checklist; one the checklist does not have yet, the start of its words."""
    words = now["titles"].get(i, i)
    return now["names"].get(i) or (words if len(words) <= NAME else words[:NAME - 1].rstrip("\\ ") + "…")


def _waits(now, left: list[str], release: dict, requests: dict) -> list[str]:
    """What keeps a pack from starting, by name: the pack of this release that has it, the feature, or the request to another project."""
    out = {i for i, s in now["state"].items() if s not in BUILT} - set(left)
    holds = {f: k for k in release["packs"] for f in now["all_packs"][k]["features"]}
    said = [w for i in left for w in before(i, needs_of(now, i), requests, out)]
    called = [f"{known(now, holds[w])['name']} ({holds[w]})" if w in holds else f"{_name(now, w)} ({w})" if w in now["state"] else w for w in said]
    return list(dict.fromkeys(called))


def view(now, release: dict, rows: list[dict]) -> list[str]:
    done = [r for r in rows if r["state"] == "done"]
    title = T("table.title", name=release["name"], done=len(done), n=len(rows), built=sum(r["built"] for r in rows), all=sum(r["all"] for r in rows))
    others = [r["name"] for r in open_rows(now) if folded(r["name"]) != folded(release["name"]) and r["packs"]]
    lost = [k for r in now.rows if r["name"] == release["name"] for k in r["packs"] if PACK.match(k) and k not in now["all_packs"]]
    if not rows:
        return [title, "", T("table.none")]
    return [title, "", T("table.columns"), "|---|---|---|:-:|---|", *map(_row, rows),
            *([""] if others or lost else []), *([T("table.others", names=_some(others, ", "))] if others else []),
            *([T("table.lost", ids=", ".join(lost))] if lost else [])]


def _row(r: dict) -> str:
    waits = _some(r["waits"])
    if not waits and r["state"] in ("waiting", "empty"):
        waits = T(f"table.{'turn' if r['state'] == 'waiting' else 'no_feature'}")
    name = f"{r['icon']} {r['name']}".strip()
    name = f"**{name}**" if r["state"] == "next" else name
    return f"| {T('table.' + r['state'])} | {name} ({r['id']}) | {r['gets']} | {r['built']}/{r['all']} | {waits} |"


def suggestion(rows: list[dict]) -> str | None:
    """What to type for the next line; None when the table has no line to start, and the plan says what comes."""
    if step := [r for r in rows if r["state"] == "next"]:
        return f"👉 `{call(step)}`"
    empty = next((r for r in rows if r["state"] == "empty"), None)
    alone = empty and all(r["state"] in ("done", "empty") for r in rows)
    return f"👉 `/roadmap unfold {empty['id']}`" if alone else None
