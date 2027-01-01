"""The round the last hand test opened (F257): what its notes asked for in the release under test and is not built yet, the corrections and
the small ideas (F258). It is work underway, so it comes before what the doctor asks and before anything new."""
from __future__ import annotations

from health.satisfaction import _vkey, to_correct
from ledger.ledger import ledger_lines
from project.track import BUILT, in_order, pointer, stretch


def named(now, kinds: dict[str, int], **typed: str | None) -> dict[str, list[str]]:
    """The items the triage puts in the round, as typed: its corrections (`round`) and its small `ideas`."""
    found = {k: [i for i in map(str.strip, v.split(",")) if i] for k, v in typed.items() if v is not None}
    lost = [i for ids in found.values() for i in ids if i not in now["state"]]
    if lost:
        raise ValueError(f"{', '.join(lost)}: no item of this plan has that id")
    if found.get("ideas") and not kinds.get("correction") and not kinds.get("hostile"):
        raise ValueError("--ideas: with no correction there is no round, and an idea goes to the next plan")
    return found


def waiting(now) -> list[str]:
    """What is left of the round, each after what it depends on. The triage names its items (`--notes ... --round`)."""
    tests, after = _since(ledger_lines(now.project))
    if not tests:
        return []
    ideas = _ideas(tests)
    asked = ideas + [i for line in tests for i in line.get("round") or []]
    if "round" not in tests[-1]:
        asked += _likely(now, to_correct(tests[-1]) - len(after - set(ideas)), ideas)
    inside = _scope(now)
    return in_order(now, [i for i in inside if i in asked])


def let_go(now) -> list[str]:
    """The small ideas still open when the test of this version approved it and asked for no correction: an idea never holds a release."""
    lines = ledger_lines(now.project)
    last = max((n for n, line in enumerate(lines) if line.get("kind") == "notes"), default=None)
    if last is None or _vkey(lines[last].get("version")) != _vkey(now["version"]) or to_correct(lines[last]) > 0 or not lines[last].get("approve"):
        return []
    return [i for i in _ideas(_since(lines[:last])[0]) if now["state"].get(i, BUILT[0]) not in BUILT]


def _ideas(tests: list[dict]) -> list[str]:
    return [i for line in tests for i in line.get("ideas") or []]


def _since(lines: list[dict]) -> tuple[list[dict], set[str]]:
    """The hand tests since the last one that asked for no correction, and what was built after the newest."""
    tests, after = [], set()
    for line in reversed(lines):
        if line.get("kind") == "feature" and not tests:
            after |= set(line.get("ids") or [])
        elif line.get("kind") == "notes":
            if to_correct(line) <= 0:
                break
            tests.insert(0, line)
    return tests, after


def _scope(now) -> list[str]:
    """What the release under test still lacks: up to the pointer; with none, its packs; with no release either, the plan."""
    if pointer(now):
        return stretch(now)
    return [i for r in now["releases"] for i in r["ids"]] if now["releases"] else list(now["state"])


def _likely(now, n: int, ideas: list[str]) -> list[str]:
    """A line written before the triage named its items says only how many: the newest ids, outside the packs nobody began."""
    packs = [v["features"] for v in now["all_packs"].values()]
    new = {i for ids in packs if not any(now["state"].get(i) in BUILT for i in ids) for i in ids}
    left = [i for i in in_order(now, _scope(now)) if i not in new and i not in ideas]
    return sorted(left, key=lambda i: int("".join(filter(str.isdigit, i)) or 0))[-n:] if n > 0 else []
