"""The table of a release (F232): its packs are the lines, each with its state, what the author gets, how much is built and what it
waits for. It is drawn here and nowhere else, so every screen shows the same one."""
from __future__ import annotations

from pack import forecast
from pack.blocks import before, needs_of
from pack.cut import open_of
from pack.packview import call, clipped, known, plain_name
from pack.round import waiting
from pack.run import free, next_step
from project.releases import called as release_called, open_rows
from project.track import BUILT
from sources.lang import T

MOST = 3  # names in a cell or a line; the rest is a number


def lines(p, now, release: dict, requests: dict, gone: list[str] = ()) -> list[dict]:
    """The packs in the order of the release, each with its state: `done`, `doing`, `next`, `waiting` or `empty`. What is `gone` holds none."""
    out = [_line(now, k, release, requests, gone) for k in release["packs"]]
    if not any(line["state"] == "doing" for line in out):  # what is underway is finished before anything starts
        coming = _coming(p, now, release, [line["id"] for line in out if line["state"] != "done"], requests)
        out = [{**line, "state": "next", "waits": []} if line["id"] in coming else line for line in out]
    return out


def _coming(p, now, release: dict, packs: list[str], requests: dict) -> list[str]:
    """The lines to build now, of the `packs` not done: the pack of what the last test asked for; else the step of the pipeline the author follows, when all
    of it is free; else the first free pack."""
    asked = set(waiting(now))
    fixing = [k for k in packs if asked & set(now["all_packs"][k]["features"]) and free(now, k, requests)]
    if fixing:
        return fixing[:1]
    step = [b["id"] for b in next_step(now, forecast.of(p, release["name"]))]
    if step and all(k in packs and free(now, k, requests) for k in step):
        return step
    return [k for k in packs if free(now, k, requests)][:1]


def _state(now, k: str, left: list[str], yours: list[str]) -> str:
    if k in now.twice:
        return "waiting"
    if not now["all_packs"][k]["features"]:
        return "empty"
    if not left:
        return "yours" if yours else "done"
    return "doing" if any(now["state"].get(i) == "doing" for i in left) else "waiting"


def _line(now, k: str, release: dict, requests: dict, gone: list[str]) -> dict:
    mine = now.planned([f for f in now["all_packs"][k]["features"] if f in now["state"]])
    unbuilt = open_of(now, k)
    left = [i for i in unbuilt if i not in gone]
    yours = [now.yours[i] or _name(now, i) for i in now["all_packs"][k]["features"] if i in now.yours]
    state = _state(now, k, left, yours)
    waits = {"waiting": lambda: [T("table.twice")] if k in now.twice else _waits(now, left, release, requests), "yours": lambda: yours}
    return {**known(now, k), "name": plain_name(now["all_packs"][k]["name"]), "state": state, "built": len(mine) - sum(i in unbuilt for i in mine), "all": len(mine), "gets": _gets(now, k, mine),
            "waits": waits.get(state, list)()}


def _gets(now, k: str, mine: list[str]) -> str:
    """What the author has when it is over, from its story; a pack with none says the names of its features."""
    if end := now.stories.get(k, {}).get("end"):
        return end
    names = [_name(now, i) for i in mine or now["all_packs"][k]["features"]]
    return _some(names)


def _some(names: list[str], by: str = "; ") -> str:
    return by.join(names[:MOST]) + (f" +{len(names) - MOST}" if len(names) > MOST else "")


def _name(now, i: str) -> str:
    """Its title in the checklist; one the checklist does not have yet, the start of its words."""
    return now["names"].get(i) or clipped(now["titles"].get(i, i))


def _waits(now, left: list[str], release: dict, requests: dict) -> list[str]:
    """What keeps a pack from starting, by name: the pack of this release that has it, the feature, or the request to another project."""
    out = {i for i, s in now["state"].items() if s not in BUILT} - set(left)
    holds = {f: k for k in release["packs"] for f in now["all_packs"][k]["features"]}
    said = [w for i in left for w in before(i, needs_of(now, i), requests, out)]
    lost = [T("table.unknown", id=i) for i in left if i not in now["state"]]
    called = [f"✋ {_name(now, w)} ({w})" if w in now.yours else f"{known(now, holds[w])['name']} ({holds[w]})" if w in holds else f"{_name(now, w)} ({w})" if w in now["state"] else w for w in said]
    return list(dict.fromkeys(lost + called))


def view(now, release: dict, rows: list[dict]) -> list[str]:
    done = [r for r in rows if r["state"] == "done"]
    title = T("table.title", name=release_called(release), done=len(done), n=len(rows), built=sum(r["built"] for r in rows), all=sum(r["all"] for r in rows))
    others = [release_called(r) for r in open_rows(now) if r != release and r["packs"]]
    lost = release["lost"]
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
    alone = empty and all(r["state"] in ("done", "yours", "empty") for r in rows)
    return f"👉 `/roadmap unfold {empty['id']}`" if alone else None
