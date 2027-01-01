"""`/pack P1`: the `/feature` that builds a pack of the plan (F224, F231). What runs is the row of the roadmap as it is now, so a
finding written in a feature runs with it; what is built, underway or waiting is refused, with the reason."""
from __future__ import annotations

import re

from pack import forecast, split
from pack.blocks import form_of, needs_of, opens_agents, share
from pack.cut import open_of
from pack.packview import call, called, known
from pack.proposal import other_meaning
from project.plan import PACK
from project.releases import open_rows, row_of
from project.track import BUILT, in_order
from sources.lang import T

FORMS = ("delegate", "subagents", split.MAX)


def run(p, now, typed: str, requests: dict, flags: dict[str, bool], effort: str | None, high: list[str]) -> dict:
    """The command of the packs typed, `P1` or `[P1, P3]`, and what the split of it reads, when the files were foreseen."""
    packs = [_pack(p, now, k) for k in typed_packs(p, now, typed, requests)]
    ids = _ready(now, packs, requests)
    foreseen = {i: files for b in packs for i, files in b["cut"]["files"].items()}
    form = _form(now, packs, flags, foreseen, requests)
    _follow(p, now, packs)
    alone = {i for b in packs for i in b["alone"]}
    entries = {i: {"files": foreseen[i], **({"opens_agents": True} if i in alone else {})} for i in ids if i in foreseen}
    return {"packs": [called(b) for b in packs], "run": _command(ids, form, flags, effort, high),
            "split": {**entries, "one_writer": any(b["cut"]["one_writer"] for b in packs)} if len(entries) == len(ids) else None}


def typed_packs(p, now, typed: str, requests: dict) -> list[str]:
    """The packs the author typed. An id that meant another one in a proposal of before is refused, by name."""
    asked = list(dict.fromkeys(w.upper() for w in re.findall(r"[^\s,\[\]]+", typed)))
    if why := other_meaning(p, now, asked):
        raise ValueError(f"{why}. {T('pack.again')}")
    return _known(p, now, asked, requests)


def _pack(p, now, k: str) -> dict:
    """A pack of the plan, with the features left, what was foreseen of its release, and the ones only the session can build: the plan
    says it, or the forecast does."""
    cut = forecast.of(p, release_of(now, k))
    return {**known(now, k), "ids": open_of(now, k), "cut": cut, "alone": _alone(now, cut, k), "release": release_of(now, k)}


def _alone(now, cut: dict, k: str) -> list[str]:
    return [i for i in open_of(now, k) if i in cut["alone"] or opens_agents(now, i)]


def _left(now, cut: dict, step: list[str]) -> list[str]:
    """What is left of a step that still runs together: a pack marked since the cut as one that opens agents goes by itself, after the others."""
    left = [k for k in step if k in now["all_packs"] and open_of(now, k)]
    return [k for k in left if not _alone(now, cut, k)] or left[:1]


def next_step(now, cut: dict, letter: str | None = None) -> list[dict]:
    """The first step still to build of the pipeline the author follows, and with none followed yet, of the marked one, which is the first."""
    lines = cut["pipelines"]
    steps = lines.get(letter or cut["follows"]) or next(iter(lines.values()), [])
    return [known(now, k) for k in next(filter(None, (_left(now, cut, step) for step in steps)), [])]


def current(now) -> dict | None:
    """The release being built, whose table is on the screen: the first open one with something left; with none, the first that has packs."""
    rows = [r for r in open_rows(now) if r["packs"]]
    left = lambda k: open_of(now, k) or not now["all_packs"][k]["features"]
    return next((r for r in rows if any(map(left, r["packs"]))), rows[0] if rows else None)


def release_of(now, k: str) -> str:
    return (row_of(now, k) or {"name": ""})["name"]


def _known(p, now, asked: list[str], requests: dict) -> list[str]:
    """The packs typed, in the order of their release. An id with two rows in the plan means none of them."""
    if building := current(now):
        cut = forecast.of(p, building["name"])
        if letter := next((k for k in asked if k in cut["pipelines"]), None):
            raise ValueError(f"{T('pack.whole')}: {_begin(p, now, cut, letter, requests)}")
    wrong = [k for k in asked if k not in now["all_packs"]]
    if wrong or not asked:
        near = [k for r in open_rows(now) for k in r["packs"] if open_of(now, k)] or now["packs"]
        if not near:
            raise ValueError(T("pack.no_pack"))
        raise ValueError(T("pack.unknown", ids=", ".join(wrong) or "—", known=", ".join(near[:12]) or "—"))
    if twice := [k for k in asked if k in now.twice]:
        raise ValueError(T("pack.two_rows", ids=", ".join(twice)))
    inside = [k for r in open_rows(now) for k in r["packs"]]
    return sorted(asked, key=lambda k: inside.index(k) if k in inside else len(inside))


def _begin(p, now, cut: dict, letter: str, requests: dict) -> str:
    """The step a whole pipeline begins by, or why that step would be refused too."""
    step = next_step(now, cut, letter)
    if not step:
        return T("pack.over")
    try:
        _ready(now, [_pack(p, now, b["id"]) for b in step], requests)
    except ValueError as e:
        return str(e)
    return T("pack.begin", call=call(step))


def _ready(now, packs: list[dict], requests: dict) -> list[str]:
    """The features to build, each after what it waits for. Refuses what is built, has no feature, is underway, or waits."""
    for b in packs:
        if not now["all_packs"][b["id"]]["features"]:
            raise ValueError(T("pack.empty", pack=called(b), id=b["id"]))
        if not b["ids"]:
            raise ValueError(T("pack.built", pack=called(b)))
    ids = [i for b in packs for i in b["ids"]]
    if doing := [i for i in ids if now["state"].get(i) == "doing"]:
        raise ValueError(f"{', '.join(doing)}: {T('pack.underway')}")
    found = split.batch(now, ",".join(ids), requests)
    if held := [c for c in found if c["held"]]:
        waited = {d for c in held for d in needs_of(now, c["id"]) if now["state"].get(d) not in BUILT} - set(ids)
        first = next((k for r in open_rows(now) for k in r["packs"] if waited & set(open_of(now, k)) and free(now, k, requests)), None)
        raise ValueError(". ".join(["; ".join(f"{c['id']}: {c['held']}" for c in held), *([T("pack.before", call=f"/pack {first}")] if first else [])]))
    return [c["id"] for c in found]


def free(now, k: str, requests: dict) -> bool:
    """Nothing keeps this pack from being built now. One id with two rows is no pack: nobody knows which."""
    if k in now.twice:
        return False
    ids = open_of(now, k)
    try:
        return bool(ids) and all(now["state"].get(i) != "doing" for i in ids) and not any(c["held"] for c in split.batch(now, ",".join(ids), requests))
    except ValueError:  # a feature the backlog does not have
        return False


def _form(now, packs: list[dict], flags: dict[str, bool], foreseen: dict, requests: dict) -> str | None:
    """How the packs are built: as typed; one alone, by one agent, or by the session when it opens agents; several, at the same
    time when their files were foreseen and nothing ties them, by one agent in series when nobody read their files."""
    typed, alone = form_of(flags), [b for b in packs if b["alone"]]
    if typed == "delegate" and alone:
        raise ValueError(T("pack.opens", which=", ".join(map(called, alone))))
    if typed or False in (flags.get("delegate"), flags.get("subagents")):
        return typed
    if len(packs) == 1:
        return None if alone else "delegate"
    if any(i not in foreseen for b in packs for i in b["ids"]) and not alone:
        return "delegate"
    if why := _apart(now, packs, alone, foreseen):
        first = next((T("pack.before", call=call([b])) for b in packs if free(now, b["id"], requests)), None)
        series = None if alone else T("pack.or_series", call=f"{call(packs)} --delegate")
        raise ValueError(" ".join(filter(None, (f"{why}.", first, series))))
    return "subagents"


def _apart(now, packs: list[dict], alone: list[dict], foreseen: dict) -> str | None:
    """What forbids these packs to run at the same time."""
    if any(b["cut"]["one_writer"] for b in packs):
        return T("pack.one_writer").rstrip(".")
    if alone:
        return T("pack.opens", which=", ".join(map(called, alone)))
    needs = lambda a, b: any(i in needs_of(now, j) for i in b["ids"] for j in a["ids"])
    shares = lambda a, b: any(share(foreseen[i], foreseen[j]) for i in a["ids"] for j in b["ids"])
    pairs = ((b, a) if needs(a, b) else (a, b) if needs(b, a) or shares(a, b) else None for n, b in enumerate(packs) for a in packs[:n])
    pair = next(filter(None, pairs), None)
    return pair and T("pack.not_together", second=called(pair[1]), first=called(pair[0]))


def _follow(p, now, packs: list[dict]) -> None:
    """Which pipeline the author follows, kept, since what is left of a step of one may be a step of another (F228)."""
    cut, typed = packs[0]["cut"], {b["id"] for b in packs}
    mine = [letter for letter, steps in cut["pipelines"].items() if any(typed == set(_left(now, cut, step)) for step in steps)]
    if mine and cut["follows"] not in mine:
        forecast.keep(p, packs[0]["release"], follows=mine[0])


def _command(ids: list[str], form: str | None, flags: dict[str, bool], effort: str | None, high: list[str]) -> str:
    """Typing the id is the yes: `/feature` does not stop at the plan, unless `--no-dont-ask` was typed."""
    words = _built(form, flags) + [f"{'' if on else 'no-'}{f}" for f, on in flags.items() if f not in FORMS or (f, on) == ("subagents", False)]
    words += [f"effort {effort}"] * bool(effort) + [f"high {name}" for name in high]
    return f"/feature {ids[0] if len(ids) == 1 else '[' + ', '.join(ids) + ']'}" + "".join(f" --{w}" for w in words)


def _built(form: str | None, flags: dict[str, bool]) -> list[str]:
    """The flag of the form, and the yes, which `--delegate` already carries."""
    if form == "delegate":
        return [form]
    most = f" {split.MAX}" if form and flags.get(split.MAX) else ""
    return [f"{form}{most}"] * bool(form) + ["dont-ask"] * ("dont-ask" not in flags)
