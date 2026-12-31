"""The case of a hand test (F234): what varies in it, as the project says in a file it owns, and which cases were already
played, kept in the ledger. Flow only reads that file: a command written in a repo is never run from here."""
from __future__ import annotations

import datetime as dt
import json
import unicodedata
from itertools import combinations
from math import prod
from typing import NamedTuple

from sources.lang import T
from ledger.ledger import keep_line, ledger_lines

FILE = ".claude/flow-cases.json"
LAST = 5  # the cases the summary names
WIDE, LONG = 8, 30  # a table with more columns or rows than this is no longer read at a glance: the summary takes its place


class Test(NamedTuple):
    """A case kept: who played it, and the items that fix what broke in it (F235)."""
    version: str
    case: dict[str, str]
    player: bool = False
    broke: tuple[str, ...] = ()
    fixed: tuple[str, ...] = ()  # the items, of what broke before in this case, that were ready when it was played


def _name(x) -> str:
    return " ".join(unicodedata.normalize("NFC", str(x)).split())


def _loose(x) -> str:
    return "".join(c for c in unicodedata.normalize("NFKD", _name(x)) if not unicodedata.combining(c)).casefold()


def _plain(v) -> bool:
    """A name or a number, which is all a value can be; `null` and `true` are none."""
    return isinstance(v, (str, int, float)) and not isinstance(v, bool) and bool(_name(v))


def once(pairs: list) -> dict:
    """An object of JSON whose names are each said once: json alone keeps the last one, in silence."""
    if len({k for k, _ in pairs}) != len(pairs):
        raise ValueError(f"{', '.join(k for k, _ in pairs)}: a name twice")
    return dict(pairs)


def axes(p) -> dict[str, list[str]]:
    """What varies and its values, in the order written; empty when the project says nothing."""
    path = p.home / FILE
    if not path.is_file():
        return {}
    try:
        found = json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=once)
    except ValueError as e:  # not UTF-8, or not JSON
        raise ValueError(T("case.unread", path=FILE, why=e)) from None
    if not (isinstance(found, dict) and found and all(_name(k) and isinstance(v, list) and v and all(map(_plain, v)) for k, v in found.items())):
        raise ValueError(T("case.shape", path=FILE))
    out = {_name(k): list(dict.fromkeys(map(_name, v))) for k, v in found.items()}
    if len(out) != len(found):
        raise ValueError(T("case.shape", path=FILE))
    return out


def _which(typed, known) -> str | None:
    """The name of the project for what was typed: as it is written, or else with no accent and in any case, when only one
    fits (`avó` and `avô` are two)."""
    if _name(typed) in known:
        return _name(typed)
    near = [k for k in known if _loose(k) == _loose(typed)]
    return near[0] if len(near) == 1 else None


def matched(case, varies: dict[str, list[str]]) -> dict[str, str]:
    if not isinstance(case, dict) or not case:
        raise ValueError(T("case.sent"))
    out: dict[str, str] = {}
    for axis, value in case.items():
        a = _which(axis, varies)
        if a is None or a in out:
            raise ValueError(T("case.no_axis", axis=axis, axes=", ".join(varies)))
        v = _which(value, varies[a]) if _plain(value) else None
        if v is None:
            raise ValueError(T("case.no_value", axis=a, value=value, values=", ".join(varies[a])))
        out[a] = v
    return {a: out[a] for a in varies if a in out}


def keep_cases(p, version: str, raw: bytes, player: bool = False, broke: list[str] | None = None,
               ready: frozenset[str] = frozenset()) -> list[dict[str, str]]:
    """The cases played in the test of a version, by the standard input: `[{"Character": "Ana"}, ...]`. All or none. `broke`
    names the items that fix what went wrong in them: the die brings the case back when they are `ready` to try, until it is played with them."""
    varies = axes(p)
    if not varies:
        raise ValueError(T("case.none"))
    try:
        sent = json.loads(raw.decode("utf-8-sig"), object_pairs_hook=once)
    except ValueError:
        raise ValueError(T("case.sent")) from None
    if not isinstance(sent, list) or not sent:
        raise ValueError(T("case.sent"))
    found = [matched(c, varies) for c in sent]
    before = tests_kept(p, varies)
    for case in found:
        fixed = sorted({i for t in before if within(t.case, case) for i in t.broke} & ready)
        keep_line(p, {"at": dt.datetime.now().astimezone().isoformat(timespec="seconds"), "project": p.title, "kind": "case",
                      "version": version, "case": case, **({"by": "player"} if player else {}), **({"broke": broke} if broke else {}),
                      **({"tried": fixed} if fixed else {})})
    return found


def within(part: dict[str, str], case: dict[str, str]) -> bool:
    return bool(part) and part.items() <= case.items()


def _ids(x) -> tuple[str, ...]:
    return tuple(map(str, x)) if isinstance(x, list) else ()


def tests_kept(p, varies: dict[str, list[str]]) -> list[Test]:
    """Each case kept, the oldest first, with its version. What left the list leaves the case; a value written another
    way is another value, and starts new."""
    out = []
    for l in ledger_lines(p):
        if l.get("kind") == "case" and l.get("case"):
            was = l["case"]  # kept in the names of the file: nothing is forgiven here, or `avó` gone would count as `avô`
            gone = any(a in varies and v not in varies[a] for a, v in was.items())
            broke = None if gone else l.get("broke")  # a case that can no longer be played has nothing to come back for
            out.append(Test(str(l.get("version", "?")), {a: was[a] for a in varies if was.get(a) in varies[a]}, l.get("by") == "player",
                            _ids(broke), _ids(l.get("tried"))))
    return out


def played(p, varies: dict[str, list[str]]) -> list[tuple[str, dict[str, str]]]:
    return [(t.version, t.case) for t in tests_kept(p, varies)]


def said(case: dict[str, str]) -> str:
    return " · ".join(case.values())


def _cell(x: str) -> str:
    return x.replace("|", "\\|")


def _table(varies: dict[str, list[str]], tests: list) -> list[str]:
    """One row per value of the first thing that varies, one column per value of the second, when there is one."""
    (row, rows), *more = varies.items()
    col, cols = more[0] if more else (None, [None])
    out = [f"| {_cell(row)} | " + " | ".join(_cell(c) if col else T("case.tested") for c in cols) + " |", "|---|" + ":-:|" * len(cols)]
    for r in rows:
        cells = []
        for c in cols:
            hits = [v for v, case in tests if case.get(row) == r and (col is None or case.get(col) == c)]
            cells.append(f"{len(hits)}× · v{hits[-1].lstrip('vV')}" if hits else "🆕")
        out.append(f"| **{_cell(r)}** | " + " | ".join(cells) + " |")
    return out


def _summary(varies: dict[str, list[str]], tests: list) -> list[str]:
    """With three things or more, or too many values for one table: what was never tried of each, and the pairs met."""
    out = [T("case.columns"), "|---|:-:|---|"]
    for a, values in varies.items():
        new = [v for v in values if all(case.get(a) != v for _, case in tests)]
        more = f" +{len(new) - WIDE}" if len(new) > WIDE else ""
        out.append(f"| **{_cell(a)}** | {len(values) - len(new)}/{len(values)} | " + (_cell(", ".join(new[:WIDE])) + more or "–") + " |")
    if len(varies) > 1:
        out += ["", T("case.pair_columns"), "|---|:-:|"]
        for a, b in combinations(varies, 2):
            met = {(case[a], case[b]) for _, case in tests if a in case and b in case}
            out.append(f"| {_cell(a)} × {_cell(b)} | {len(met)}/{len(varies[a]) * len(varies[b])} |")
    last = [f"{said(case)} (v{v.lstrip('vV')})" for v, case in reversed(tests) if case][:LAST]
    if last:
        out += ["", f"- {T('case.last')}: {'; '.join(last)}"]
    return out


def case_table(p) -> list[str]:
    varies = axes(p)
    if not varies:
        return [f"🎲 {T('case.none')}"]
    tests = played(p, varies)
    whole = {tuple(c.values()) for _, c in tests if len(c) == len(varies)}
    part = sum(len(c) < len(varies) for _, c in tests)
    sizes = [len(v) for v in varies.values()]
    small = len(varies) < 3 and sizes[0] <= LONG and (len(varies) == 1 or sizes[1] <= WIDE)
    if len(varies) == 2 and sizes[1] > WIDE >= sizes[0] and sizes[1] <= LONG:  # the long list goes down, not across
        varies, small = dict(reversed(varies.items())), True
    return [f"🎲 {' × '.join(varies)} · {T('case.count', n=prod(sizes))} · {T('case.done', n=len(whole))}", "",
            *(_table if small else _summary)(varies, tests), *(["", f"- ⚪ {T('case.part', n=part)}"] if part else [])]
