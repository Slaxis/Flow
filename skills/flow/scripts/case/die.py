"""The die of the hand test (F235): one case to play now, and why that one. The order is fixed and only a tie is drawn: most
failures need one or two things together (the pairs), and a test that costs a person minutes is worth spreading. The same
history gives the same order, so a second roll is the next of it."""
from __future__ import annotations

import json
import random
from itertools import combinations, product
from math import prod

from case.cases import Test, axes, matched, once, said, tests_kept, within
from sources.lang import T

FIXED_IN = ("dev", "done")  # the states of an item whose fix the author can already try
WHOLE = 5000  # with more cases than this they are drawn, not listed
DRAWN = 500  # of each way of drawing
NEAR = (4, 2, 1)  # how much each of the last three tests of the author weighs in the distance


def _pairs(case: dict[str, str]) -> set:
    return set(combinations(case.items(), 2))


class Die:
    """What a roll weighs: what varies, the tests kept, the state of the items, and the values the last delivery touched."""

    def __init__(self, varies: dict[str, list[str]], tests: list[Test], version: str, state: dict[str, str], touched: dict[str, list[str]]):
        self.varies, self.version = varies, version
        self.mine = [t for t in tests if not t.player]
        self.seen = {part for t in self.mine for part in t.case.items()}
        self.met = {pair for t in tests for pair in _pairs(t.case)}
        self.last = {tuple(t.case.items()): (k, t.version) for k, t in enumerate(tests) if len(t.case) == len(varies)}
        now = {part for t in self.mine if t.version == version for part in t.case.items()}
        self.touched = {(a, v) for a, values in touched.items() for v in values} - now
        self.back = [t for k, t in enumerate(tests) if t.case and t.broke and all(state.get(i) in FIXED_IN for i in t.broke)
                     and not any(not u.player and within(t.case, u.case) and set(t.broke) <= set(u.fixed) for u in tests[k + 1:])]
        self.seed = json.dumps([varies, version, len(tests)], ensure_ascii=False)

    def new_values(self, case) -> list[tuple[str, str]]:
        return [part for part in case.items() if part not in self.seen]

    def missing(self) -> dict[str, int]:
        """How many values of each thing the author never tested."""
        return {a: sum((a, v) not in self.seen for v in values) for a, values in self.varies.items()}

    def _rank(self, case: dict[str, str]) -> tuple:
        played = self.last.get(tuple(case.items()))
        far = sum(w * sum(t.case.get(a) != v for a, v in case.items()) for w, t in zip(NEAR, reversed(self.mine)))
        return (any(within(t.case, case) for t in self.back), len(self.touched & case.items()), len(self.new_values(case)),
                played is None, len(_pairs(case) - self.met), -played[0] if played else 0, far)

    def _cases(self, rng: random.Random) -> list[dict[str, str]]:
        if prod(map(len, self.varies.values())) <= WHOLE:
            return [dict(zip(self.varies, values)) for values in product(*self.varies.values())]
        pools = {a: [v for v in values if (a, v) in self.touched] or [v for v in values if (a, v) not in self.seen] or values
                 for a, values in self.varies.items()}
        parts = [t.case for t in self.back] or [{}]
        ways = [(pools, parts), (self.varies, parts), (self.varies, [{}])]  # the best, and then others for the next rolls
        drawn = [{a: rng.choice(pool) for a, pool in way.items()} | fixed[k % len(fixed)] for way, fixed in ways for k in range(DRAWN)]
        return list({tuple(c.items()): c for c in drawn}.values())

    def order(self) -> list[dict[str, str]]:
        """Every case, or those drawn when they are too many, the one worth the most first."""
        rng = random.Random(self.seed)
        cases = self._cases(rng)
        rng.shuffle(cases)
        return sorted(cases, key=self._rank, reverse=True)

    def _called(self, part: tuple[str, str]) -> str:
        """The value, with the thing it belongs to when two things share it."""
        a, v = part
        return f"{v} ({a})" if sum(v in values for values in self.varies.values()) > 1 else v

    def why(self, case: dict[str, str], first: bool = True) -> str:
        """The reason of a case; only the first of the order can speak for all the others."""
        back = next((t for t in self.back if within(t.case, case)), None)
        if back:
            return T("die.back", version=back.version.lstrip("vV"), ids=", ".join(back.broke))
        for found, key in ((self.touched & case.items(), "die.touched"), (self.new_values(case), "die.value")):
            if found:
                return T(key, values=", ".join(self._called(part) for part in case.items() if part in found))
        pair = next((p for p in combinations(case.items(), 2) if p not in self.met), None)
        if pair:
            return T("die.pair", one=self._called(pair[0]), other=self._called(pair[1]))
        played = self.last.get(tuple(case.items()))
        return T("die.old" if first else "die.again", version=played[1].lstrip("vV")) if played else T("die.whole")


def roll_lines(p, version: str, state: dict[str, str], nth: int = 1, raw: bytes = b"") -> list[str]:
    """The nth case of the order, its reason, and what is left of the author's goal: every value once."""
    varies = axes(p)
    if not varies:
        return [f"🎲 {T('case.none')}"]
    die = Die(varies, tests_kept(p, varies), version, state, _touched(raw, varies))
    order = die.order()
    turn, missing = (nth - 1) % len(order), die.missing()
    case = order[turn]
    left = " · ".join(f"{len(varies[a]) - n}/{len(varies[a])} {a}" for a, n in missing.items())
    goal = T("die.goal", seen=left)
    if not (any(missing.values()) or die.back or die.touched):
        goal = T("die.enough")
    return [f"🎲 **{said(case)}** · {die.why(case, first=not turn)}", f"- 🎯 {goal}"]


def _touched(raw: bytes, varies: dict[str, list[str]]) -> dict[str, list[str]]:
    """What the delivery touched, by the standard input: `{"job": ["smith"]}`. Nothing sent, nothing touched."""
    if not raw.strip():
        return {}
    try:
        sent = json.loads(raw.decode("utf-8-sig"), object_pairs_hook=once)
    except ValueError:
        sent = None
    if not isinstance(sent, dict) or not all(isinstance(v, list) for v in sent.values()):
        raise ValueError(T("die.sent"))
    out: dict[str, list[str]] = {}
    for axis, values in sent.items():
        for value in values:
            for a, v in matched({axis: value}, varies).items():
                out.setdefault(a, []).append(v)
    return out
