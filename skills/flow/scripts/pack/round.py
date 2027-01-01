"""The round the last hand test opened (F257): what its notes asked for in the release under test and is not built yet. It is work
underway, so it comes before what the doctor asks and before anything new."""
from __future__ import annotations

from health.satisfaction import to_correct
from ledger.ledger import ledger_lines
from project.track import BUILT, in_order, pointer, stretch


def waiting(now) -> list[str]:
    """What is left of the round, each after what it depends on. The triage names its items (`--notes ... --round`)."""
    tests, after = _tests(now)
    if not tests:
        return []
    asked = [i for line in tests for i in line.get("round") or []]
    if "round" not in tests[-1]:
        asked += _likely(now, to_correct(tests[-1]) - len(after))
    inside = _scope(now)
    return in_order(now, [i for i in inside if i in asked])


def _tests(now) -> tuple[list[dict], set[str]]:
    """The hand tests since the last one that asked for no correction, and what was built after the newest."""
    tests, after = [], set()
    for line in reversed(ledger_lines(now.project)):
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


def _likely(now, n: int) -> list[str]:
    """A line written before the triage named its items says only how many: the newest ids, outside the packs nobody began."""
    packs = [v["features"] for v in now["all_packs"].values()]
    new = {i for ids in packs if not any(now["state"].get(i) in BUILT for i in ids) for i in ids}
    left = [i for i in in_order(now, _scope(now)) if i not in new]
    return sorted(left, key=lambda i: int("".join(filter(str.isdigit, i)) or 0))[-n:] if n > 0 else []
