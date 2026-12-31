"""The blueprint and the three engines (F206, decision 0029), read from `../engines.json`: five stations, four settings each,
at low, medium and high. What an effort turns on is there and nowhere else; the skills ask `flow.py --engine` what runs."""
from __future__ import annotations

import json
from pathlib import Path

from sources.lang import T

DATA = json.loads((Path(__file__).resolve().parents[2] / "engines.json").read_text(encoding="utf-8"))
STATIONS = DATA["stations"]
LEVELS = tuple(DATA["efforts"])  # from the smallest engine to the biggest
FLAG_OF = {name: s["flag"] for name, s in STATIONS.items() if "flag" in s}


def _turned_on(level: str) -> dict[str, bool]:
    return {**{flag: STATIONS[name][level]["many"] > 0 for name, flag in FLAG_OF.items()}, "subagents": DATA["efforts"][level]["subagents"]}


BY_DEFAULT = _turned_on(DATA["default"])
# What each effort says of the flags (F103). The default says nothing: there the default of each flag holds.
EFFORTS = {level: {} if level == DATA["default"] else _turned_on(level) for level in LEVELS}


def stations(typed: list[str] | None, flags: dict[str, bool]) -> list[str]:
    """The stations of `--high`, each once. One nobody knows is refused by name; so is one whose setting of high is not built
    yet, and one a flag of the same call turns off."""
    out = list(dict.fromkeys(w.strip().lower() for t in typed or [] for w in t.split(",")))
    for name in out:
        if name not in STATIONS:
            raise ValueError(T("engine.unknown", name=name, stations=", ".join(STATIONS)))
        if waits := STATIONS[name]["high"].get("waits"):
            raise ValueError(T("engine.not_built", name=name, id=waits))
        if flags.get(FLAG_OF.get(name)) is False:
            raise ValueError(T("engine.both", name=name, flag=FLAG_OF[name]))
    return out


def raised(flags: dict[str, bool], high: list[str]) -> dict[str, bool]:
    """The flags typed, with the ones of the stations raised in this call on."""
    return {**flags, **{FLAG_OF[name]: True for name in high if name in FLAG_OF}}


def running(effort: str, on: dict[str, bool], high: list[str]) -> list[dict]:
    """What each station runs in this call: its setting, and what is not built yet."""
    return [_row(name, "high" if name in high else effort, on.get(FLAG_OF.get(name), True)) for name in STATIONS]


def _row(name: str, level: str, on: bool) -> dict:
    asked, setting = STATIONS[name][level], _setting(name, level)
    row = {**STATIONS[name][setting], "station": name, "setting": setting, "agents": None,
           "asked": {k: asked[k] for k in ("many", "context")}, "waits": asked.get("waits")}
    if not on:
        return {**row, "many": 0, "core": None}
    return {**row, "core": row.get("core"), "agents": DATA["efforts"][level].get("agents") if name in FLAG_OF else None}


def _setting(name: str, level: str) -> str:
    """The setting that runs: the one of this level; built already, or the nearest below that is; and with somebody in it,
    since a flag may turn on a station its effort leaves empty."""
    at = LEVELS.index(level)
    while "waits" in STATIONS[name][LEVELS[at]]:
        at -= 1
    return next(lv for lv in LEVELS[at:] if STATIONS[name][lv]["many"])


def table(title: str, effort: str, rows: list[dict]) -> list[str]:
    """What runs in this call, one row per station."""
    more = [r["station"] for r in rows if r["agents"]]
    return [T("engine.title", title=title, effort=effort), "", T("engine.columns"), "|---|:-:|---|---|---|---|", *map(_line, rows),
            *(["", T("engine.agents", stations=", ".join(more), effort=DATA["efforts"]["high"]["agents"])] if more else [])]


def _line(r: dict) -> str:
    if not r["many"]:
        return f"| {r['station']} | — | | | | |"
    many = str(r["many"]) + (T("engine.core", n=r["core"]) if r["core"] else "")
    join = T(f"engine.join.{r['join']}") if r["many"] > 1 or r["core"] else "—"  # with one, there is nothing to join
    later = T("engine.later", n=r["asked"]["many"], context=T(f"engine.context.{r['asked']['context']}"), id=r["waits"]) if r["waits"] else ""
    return f"| {r['station']} | {many} | {T('engine.context.' + r['context'])} | {T('engine.angle.' + r['angle'])} | {join} | {later} |"
