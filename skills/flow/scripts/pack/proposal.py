"""The last proposal of `/pack`, kept so that a pack runs by its id (F223, F224): `/pack P1` is the `/feature` proposed for it,
and says which step of its pipeline comes after (F228).
It stays on this machine, in a folder that ignores itself, and each `/pack` writes over the one before. What runs is checked
against the plan of now: a pack built, changed or waiting since then is refused, with the reason."""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import re

from pack import split
from pack.blocks import form_of, needs_of
from sources.lang import T
from sources.lines import hide
from pack.packview import call, called, lettered
from project.tables import tables
from project.track import BUILT

FILE = ".claude/flow-packs/last.json"
FORMS = ("delegate", "subagents", split.MAX)


def keep(p, now, blocks: list[dict], said: dict, one_writer: bool, ways: dict) -> None:
    """The packs as the screen shows them, with what the split of `--subagents` needs and a mark of each feature as it was."""
    marks = _marks(p, now)
    packs = [{"n": b["n"], "icon": b["icon"], "name": b["name"], "ids": b["ids"], "after": b["after"], "alone": b["alone"],
              "marks": {i: marks[i] for i in b["ids"]}, "files": {i: said[i]["files"] for i in b["ids"]}} for b in blocks]
    lines = [{"id": letter, "steps": [[b["n"] for b in step] for step in steps]} for letter, steps in lettered(ways).items()]
    hide((p.home / FILE).parent)
    (p.home / FILE).write_text(json.dumps({"at": dt.datetime.now().astimezone().isoformat(timespec="seconds"), "one_writer": one_writer,
                                           "packs": packs, "pipelines": lines}, ensure_ascii=False, indent=1), encoding="utf-8")


def _marks(p, now) -> dict[str, str]:
    """Tells whether each feature asks today what it asked in the proposal: its words in the roadmap, and its row of the
    checklist but for the state, which is checked apart."""
    rows = {row[0]: [c for c in row if c not in ("todo", "doing")] for _, found in tables(p.read("checklist")) for row in found if row}
    asked = {i: "\n".join([now["titles"].get(i, ""), *rows.get(i, [])]) for i in now["state"]}
    return {i: hashlib.sha1(text.encode("utf-8")).hexdigest()[:12] for i, text in asked.items()}


def last(p) -> dict:
    try:
        kept = json.loads((p.home / FILE).read_text(encoding="utf-8"))
        shape = {"n": int, "icon": str, "name": str, "ids": list, "after": list, "alone": bool, "marks": dict, "files": dict}
        if isinstance(kept["packs"], list) and all(isinstance(b[k], t) for b in kept["packs"] for k, t in shape.items()):
            return kept
    except (OSError, ValueError, KeyError, TypeError):  # no file, or one that nobody can read
        pass
    raise ValueError(T("pack.none_kept"))


def run(p, now, typed: str, requests: dict, flags: dict[str, bool], effort: str | None, high: list[str]) -> dict:
    """The command of the packs typed, `P1` or `[P1, P3]`, and what the split of it reads."""
    kept = last(p)
    if not kept["packs"]:
        raise ValueError(f"{T('pack.nothing').strip()} {T('pack.again')}")
    if whole := _pipeline(kept, typed):
        raise ValueError(f"{T('pack.whole')}: {_begin(p, now, kept, whole, requests)}")
    packs = _chosen(kept["packs"], typed)
    _holds(p, now, packs, kept["packs"], requests)
    form = _form(packs, flags, bool(kept.get("one_writer")))
    after = _next(p, now, kept, packs)
    entries = {i: {"files": files, **({"opens_agents": True} if b["alone"] else {})} for b in packs for i, files in b["files"].items()}
    return {"packs": [called(b) for b in packs], "next": after, "run": _command([i for b in packs for i in b["ids"]], form, flags, effort, high),
            "split": {**entries, "one_writer": bool(kept.get("one_writer"))}}


def _words(typed: str) -> set[str]:
    return {w.upper() for w in re.findall(r"[^\s,\[\]]+", typed)}


def _pipelines(kept: dict) -> dict[str, list[list[int]]]:
    """The pipelines by their letters, the marked one first. A proposal of before them, or a damaged one, has none."""
    known, lines = {b["n"] for b in kept["packs"]}, kept.get("pipelines")
    try:
        out = {line["id"]: [list(step) for step in line["steps"]] for line in lines}
        return out if all(known.issuperset(step) for steps in out.values() for step in steps) else {}
    except (KeyError, TypeError):
        return {}


def _pipeline(kept: dict, typed: str) -> list[list[int]] | None:
    return next((steps for letter, steps in _pipelines(kept).items() if letter in _words(typed)), None)


def _begin(p, now, kept: dict, steps: list[list[int]], requests: dict) -> str:
    """The step a whole pipeline begins by, or why that step would be refused too."""
    step = _left(now, kept, steps, set())
    if not step:
        return f"{T('pack.over')} {T('pack.again')}"
    try:
        _holds(p, now, step, kept["packs"], requests)
    except ValueError as e:
        return str(e)
    return T("pack.begin", call=call(step))


def _next(p, now, kept: dict, packs: list[dict]) -> dict | None:
    """What the author types after these packs: the next step of the pipeline they follow, which is kept, since what is left of a
    step of one may be a step of another. With none followed yet, the marked one of those these packs are a step of."""
    typed, ready, lines = {b["n"] for b in packs}, _ready(now, kept), _pipelines(kept)
    if not lines:
        return None
    mine = [letter for letter, steps in lines.items() if any(set(step) - ready == typed for step in steps)] or list(lines)
    letter = kept["follows"] if kept.get("follows") in mine else mine[0]
    if letter != kept.get("follows"):
        (p.home / FILE).write_text(json.dumps({**kept, "follows": letter}, ensure_ascii=False, indent=1), encoding="utf-8")
    left = _left(now, kept, lines[letter], typed)
    return {"call": call(left), "packs": [called(b) for b in left]} if left else None


def _ready(now, kept: dict) -> set[int]:
    """The packs with nothing left to build."""
    return {b["n"] for b in kept["packs"] if all(now["state"].get(i, "done") in BUILT for i in b["ids"])}


def _left(now, kept: dict, steps: list[list[int]], typed: set[int]) -> list[dict]:
    """The first step with a pack still to build, and only those packs of it."""
    ready = typed | _ready(now, kept)
    step = next((rest for s in steps if (rest := set(s) - ready)), set())
    return [b for b in kept["packs"] if b["n"] in step]


def _chosen(packs: list[dict], typed: str) -> list[dict]:
    asked = _words(typed)
    wrong = sorted(asked - {f"P{b['n']}" for b in packs})
    if wrong or not asked:
        raise ValueError(T("pack.unknown", ids=", ".join(wrong) or "—", known=", ".join(f"P{b['n']}" for b in packs)))
    return [b for b in packs if f"P{b['n']}" in asked]


def _holds(p, now, packs: list[dict], every: list[dict], requests: dict) -> None:
    """Refuses what is no longer as proposed: built or dropped, underway, changed, or waiting for what is not built."""
    ids = [i for b in packs for i in b["ids"]]
    try:
        found = split.batch(now, ",".join(ids), requests)
    except ValueError as e:
        raise ValueError(f"{e}. {T('pack.again')}") from None
    _still(p, now, packs)
    if held := [c for c in found if c["held"]]:
        waited = {d for c in held for d in needs_of(now, c["id"]) if now["state"].get(d) not in BUILT} - set(ids)
        first = [b for b in every if b not in packs and waited & set(b["ids"]) and _runs(p, now, b, requests)][:1]
        raise ValueError(". ".join(["; ".join(f"{c['id']}: {c['held']}" for c in held), *(T("pack.before", call=call([b])) for b in first)]))


def _runs(p, now, b: dict, requests: dict) -> bool:
    """A refusal only names a pack that would not be refused too."""
    try:
        _still(p, now, [b])
        return not any(c["held"] for c in split.batch(now, ",".join(b["ids"]), requests))
    except ValueError:
        return False


def _still(p, now, packs: list[dict]) -> None:
    """Nobody is building them, and they ask what they asked in the proposal."""
    marks, today = {i: b["marks"].get(i) for b in packs for i in b["ids"]}, _marks(p, now)
    if doing := [i for i in marks if now["state"][i] == "doing"]:
        raise ValueError(f"{', '.join(doing)}: {T('pack.underway')}")
    if changed := [i for i, mark in marks.items() if mark != today[i]]:
        raise ValueError(f"{T('pack.changed', ids=', '.join(changed))}. {T('pack.again')}")


def _form(packs: list[dict], flags: dict[str, bool], one_writer: bool) -> str | None:
    """How the packs are built: as typed; one alone, by one agent, or by the session when it opens agents; several, at the same
    time, when the proposal said they can."""
    typed, alone = form_of(flags), [b for b in packs if b["alone"]]
    if typed == "delegate" and alone:
        raise ValueError(T("pack.opens", which=", ".join(map(called, alone))))
    if typed or False in (flags.get("delegate"), flags.get("subagents")):
        return typed
    if len(packs) == 1:
        return None if alone else "delegate"
    if why := _apart(packs, alone, one_writer):
        series = "" if alone else " " + T("pack.or_series", call=f"{call(packs)} --delegate")
        raise ValueError(f"{why}. {T('pack.before', call=call(packs[:1]))}{series}")
    return "subagents"


def _apart(packs: list[dict], alone: list[dict], one_writer: bool) -> str | None:
    """What forbids these packs to run at the same time."""
    if one_writer:
        return T("pack.one_writer").rstrip(".")
    if alone:
        return T("pack.opens", which=", ".join(map(called, alone)))
    tied = next(((a, b) for b in packs for a in packs if a["n"] in b["after"]), None)
    return tied and T("pack.not_together", second=called(tied[1]), first=called(tied[0]))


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
