"""The round of the hand tests (F257): what their notes asked for in the release under test, the corrections and the small ideas (F258). It is
work underway, so it comes before what the doctor asks and before anything new. The ledger is read from the oldest line to the newest, and
the newest word on an item wins: asked as a correction, asked as an idea, or let go by an approval."""
from __future__ import annotations

from health.satisfaction import to_correct
from ledger.ledger import ledger_lines
from project.track import BUILT, in_order, pointer


def named(now, kinds: dict[str, int], **typed: str | None) -> dict:
    """The items the triage puts in the round, as typed: its corrections (`round`) and its small `ideas`, each with the release it is of."""
    found = {k: [i for i in map(str.strip, v.split(",")) if i] for k, v in typed.items() if v is not None}
    if lost := [i for ids in found.values() for i in ids if i not in now["state"]]:
        raise ValueError(f"{', '.join(lost)}: no item of this plan has that id")
    if both := set(found.get("round", [])) & set(found.get("ideas", [])):
        raise ValueError(f"{', '.join(sorted(both))}: in --round and in --ideas; say which of the two it is")
    if found.get("ideas") and not kinds.get("correction") and not kinds.get("hostile"):
        raise ValueError("--ideas: with no correction there is no round, and an idea goes to the next plan")
    return {k: {i: _home(now, i) for i in ids} if k == "ideas" else ids for k, ids in found.items()}


def _home(now, i: str) -> str | None:
    """The open release an item is in, by its name; with none, by the pointer."""
    return next((r["name"] for r in now["releases"] if i in r["ids"]), pointer(now))


def _words(now) -> dict:
    """The last word on each item: `fix`, `ideas` and `gone`, the last two with the release. `unnamed`: the corrections of lines that name
    none, and what was `built` since the first of them."""
    blank = lambda gone: {"fix": [], "ideas": {}, "gone": gone, "unnamed": 0, "built": set()}
    said = blank({})
    for line in ledger_lines(now.project):
        if line.get("kind") == "release":
            said = blank({})
        elif line.get("kind") == "feature" and said["unnamed"]:
            said["built"] |= set(line.get("ids") or [])
        elif line.get("kind") == "notes":
            fix, ideas, n = line.get("round") or [], line.get("ideas") or {}, to_correct(line)
            other = lambda ids: [i for i in ids if i not in fix and i not in ideas]
            said.update(fix=other(said["fix"]) + fix, **{k: {i: said[k][i] for i in other(said[k])} for k in ("ideas", "gone")})
            said["ideas"] |= ideas
            said["unnamed"] += max(n, 0) if "round" not in line else 0
            if line.get("approve") and n <= 0:  # only an approval with no correction ends a round
                said = blank({**said["gone"], **said["ideas"]})
    return said


def waiting(now) -> list[str]:
    """What is left of the round in the release under test, each after what it depends on."""
    said = _words(now)
    asked = {*said["fix"], *said["ideas"], *_newest(now, said)}
    return in_order(now, [i for i in _scope(now) if i in asked])


def lost(now) -> list[str]:
    """The corrections asked for by an id the plan no longer has: merged or removed, nobody knows if what they asked was done."""
    return [i for i in _words(now)["fix"] if i not in now["state"]]


def settled(now, proven: bool = False):
    """The plan without the small ideas let go and still open, while the release that let them go is: an idea never holds a release.
    `proven`: who approved it was not the ledger, but the provers of a library."""
    said = _words(now)
    gone = {**said["gone"], **(said["ideas"] if proven else {})}
    out = [i for i, home in gone.items() if home and now["state"].get(i, BUILT[0]) not in BUILT and _home(now, i) == home]
    return now.without(out) if out else now


def _scope(now) -> list[str]:
    """The release under test: up to the pointer; with none, the ones with something built, or the first; with no release, the plan."""
    if to := pointer(now):
        return now["track"]["ids"][:now["track"]["ids"].index(to) + 1]
    rows = [r for r in now["releases"] if r["dev"]] or now["releases"][:1]
    return [i for r in rows for i in r["ids"]] if rows else list(now["state"])


def _newest(now, said: dict) -> list[str]:
    """Lines that say only how many corrections: the last items of the backlog that were open then, outside the packs nobody had begun."""
    if not said["unnamed"]:
        return []
    then = lambda i: now["state"].get(i) not in BUILT or i in said["built"]
    new = {i for v in now["all_packs"].values() if all(map(then, v["features"])) for i in v["features"]}
    inside = set(_scope(now)) - new - {*said["fix"], *said["ideas"], *said["gone"]}
    return [i for i in now.planned(now["titles"]) if i in inside and then(i)][-said["unnamed"]:]
