"""Each turn of the machine as state, action and reward (F192, decision 0027). It learns nothing and decides nothing: it keeps
the facts, on this machine, and reads them back. The start is taken when the batch starts (`--save`), the line is written
when it closes (`--ledger`), and the reward is joined when it is read, since the hand test comes later: a line once written is
never edited. What a line does not have is missing, and is said to be."""
from __future__ import annotations

import datetime as dt
import json
from pathlib import Path

from ledger.energy import moment, short
from sources.lang import T
from project.plan import checklist_states
from ledger.ledger import ledger_lines
from health.satisfaction import _vkey, face, instruction_quality, satisfaction, score, tally
from health.scoreboard import CANON_MEASURES, canon_score, measured

PARTS = ("before", "recommended", "how", "energy", "after", "reward")  # what a complete turn has
LAST = 10  # the turns shown; `--json` has them all
IN_DEV = ("dev", "done")


# ---------------------------------------------------------------- written: the start and the close of a batch

def state(p, now, found: dict | None) -> dict:
    """What Flow knows of the project now, its estimate and not the truth: `found` is what the doctor says. The canon is the
    last one measured, and `canon_at` says when."""
    last = next((l for l in reversed(ledger_lines(p)) if _canon_of(l)), {})
    sat = satisfaction(p)
    return {"version": now["version"], "canon": _canon_of(last), "canon_at": last.get("at"), "S": sat and round(sat["S"], 3),
            "q": round(instruction_quality(p)["q"], 3), "level": found and found["level"],
            "urgency": {r["field"]: r["now"]["urgency"] for r in (found or {}).get("rows", []) if r["now"]},
            "piles": {k: len(ids) for k, ids in now.piles().items()}}


def start(p, now, found: dict | None, step: dict) -> dict:
    """What the first call of a batch keeps beside the numbers of the plan. `step` is the next one of the automatic /flow:
    of its command only the skill and the ids stay, never a word of the plan."""
    return {"at": dt.datetime.now().astimezone().isoformat(timespec="milliseconds"), "project": p.title, "state": state(p, now, found),
            "recommended": {"skill": step["run"].split()[0] if step["run"] else None, "kind": step["kind"], "ids": step["ids"]}}


def read_start(p, path: str | None) -> tuple[dict, str | None]:
    """The start of this batch, from the file `--save` wrote, or why the line goes without it: there is none, a line already has
    it (`started`), or it is of another project. A file that cannot be read is an error: the line could not be put right later."""
    none = {}, T("turns.no_start")
    if not path:
        return none
    try:
        kept = json.loads(Path(path).read_text(encoding="utf-8")).get("start")
        project, kept = kept["project"], {"started": kept["at"], "before": dict(kept["state"]), "recommended": dict(kept["recommended"])}
    except (OSError, ValueError, AttributeError) as e:  # no file, no JSON, no object
        raise ValueError(T("turns.bad_start", path=path)) from e
    except (KeyError, TypeError):  # a file of an older Flow
        return none
    if project != p.title:
        return {}, T("turns.other_project", path=path, project=project)
    used = any(l.get("started") == kept["started"] for l in ledger_lines(p))
    return none if used or moment(kept["started"]) is None else (kept, None)


def close(p, now, found: dict | None, ids: list[str]) -> dict:
    """The state after, for the line of the batch. Its canon is the one the line measures; `landed` says whether the batch is
    where a hand test finds it; None with no id, since nothing says what was built."""
    after, written = state(p, now, found), {**checklist_states(p), **now["state"]}
    return {**{k: v for k, v in after.items() if k not in ("canon", "canon_at")},
            "landed": all(written.get(i) in IN_DEV for i in ids) if ids else None}


# ---------------------------------------------------------------- read: the turns, with the reward of their hand test

def turns(lines: list[dict]) -> list[dict]:
    """Every batch of the ledger, oldest first."""
    batches = [(n, l) for n, l in enumerate(lines) if l.get("kind") == "feature"]
    tests = [_test_of(lines, n, l) for n, l in batches]
    whose = _whose(lines, batches)
    judged = lambda test: len(set().union(*(whose[n] for (n, _), t in zip(batches, tests) if t == test)))
    return [_turn(l, lines[t] if t is not None else None, judged(t)) for (_, l), t in zip(batches, tests)]


def _whose(lines: list[dict], batches: list[tuple]) -> dict[int, set]:
    """The batches each line is of, each by the line that built it. One that merged what others built is of those, and is a
    batch by itself only for what no line before it says was built."""
    built: dict[tuple, set] = {}
    for n, l in batches:
        for i, merged in (_merges(lines, n, l) if _not_landed(l) else {}).items():
            built.setdefault((merged, i), set()).add(n)
    return {n: {n} if _not_landed(l) or not _ids(l) else set().union(*(built.get((n, i), {n}) for i in _ids(l))) for n, l in batches}


def _not_landed(line: dict) -> bool:
    """One written before the line said so is taken as in `dev`."""
    return not _dict(line.get("after")).get("landed", True)


def _test_of(lines: list[dict], at: int, line: dict) -> int | None:
    """The first hand test that had the batch: after it, of its version or a newer one, with something that counts. A batch
    that was not in `dev` yet is tested only after the line that merged the last of it."""
    if _not_landed(line):
        merged = list(_merges(lines, at, line).values())
        if not merged or None in merged:
            return None
        at = max(merged)
    version = _vkey(lines[at].get("version"))
    return _next(lines, at, "notes", lambda l: score(tally(l)) is not None and _vkey(l.get("version")) >= version)


def _merges(lines: list[dict], at: int, line: dict) -> dict[str, int | None]:
    """Of each feature of a batch that was not in `dev` yet, the line that merged it: a batch may be merged in parts."""
    return {i: _next(lines, at, "feature", lambda l, i=i: i in _ids(l) and not _not_landed(l)) for i in _ids(line)}


def _next(lines: list[dict], at: int, kind: str, wanted) -> int | None:
    """Where the next line of this kind that is the one wanted stands, after `at`."""
    return next((n for n, l in enumerate(lines) if n > at and l.get("kind") == kind and wanted(l)), None)


def _turn(line: dict, test: dict | None, shared: int) -> dict:
    spent = _dict(line.get("cost")).get("energy")
    energy = spent if _number(spent) else None
    before, recommended, action = _dict(line.get("before")) or None, _said(line), _action(line)
    ids, after = action["ids"], {**_dict(line.get("after")), **({"canon": c} if (c := _canon_of(line)) else {})} or None
    out = {"version": line.get("version"), "at": line.get("at"), "before": before, "recommended": recommended, "action": action,
           "followed": _followed(ids, recommended), "after": after, "energy": energy,
           "reward": test and _reward(test, shared, _moved(before, after), energy)}
    has = {**out, "how": action.get("mode") and action.get("effort")}
    return {**out, "missing": [k for k in PARTS if has[k] is None]}


def _said(line: dict) -> dict | None:
    """What Flow recommended when the batch started."""
    said = _dict(line.get("recommended"))
    return {"skill": said.get("skill"), "kind": said.get("kind"), "ids": _ids(said) or None} if said else None


def _action(line: dict) -> dict:
    """What was done, with its knobs: the ones the line has."""
    knobs = {k: line[k] for k in ("mode", "effort", "flags", "model") if line.get(k)}
    return {"ids": _ids(line), "leap": len(_ids(line)), **knobs, **({"high": line["high"]} if isinstance(line.get("high"), list) else {})}


def _reward(test: dict, shared: int, moved: float | None, energy) -> dict:
    """The parts, apart: what they weigh against each other has no number yet (the theory, equation 22). `shared` is how many
    batches the same test judged: nothing says how much of it is of each."""
    t = tally(test)
    return {"version": test.get("version"), "S": score(t), "approve": t["approve"], "expand": t["expand"],
            "correct": t["correct"] + t["untyped"], "shared": shared, "moved": moved, "energy": energy}


def _moved(before: dict | None, after: dict | None) -> float | None:
    """How much the score of the canon moved in the turn, over the measures both states have."""
    a, b = _canon(_dict(before).get("canon")), _dict(after).get("canon")
    both = measured(a, b)
    return canon_score(b, both) - canon_score(a, both) if canon_score(a, both) is not None else None


def _followed(ids: list[str], recommended: dict | None) -> bool | None:
    """Whether the batch is of what Flow recommended, whole or a part; None when nothing says."""
    if not ids or not recommended or (recommended.get("skill") == "/feature" and not recommended.get("ids")):
        return None
    return recommended.get("skill") == "/feature" and set(ids) <= set(recommended["ids"])


def _number(x) -> bool:
    return isinstance(x, (int, float)) and not isinstance(x, bool)


def _dict(x) -> dict:
    return x if isinstance(x, dict) else {}


def _ids(line: dict) -> list[str]:
    ids = line.get("ids")
    return [i for i in ids if isinstance(i, str)] if isinstance(ids, list) else []


def _canon(found) -> dict | None:
    """The measures of the canon in this summary, the ones that are numbers; None with none."""
    return {m[0]: x for m in CANON_MEASURES if _number(x := _dict(found).get(m[0]))} or None


def _canon_of(line: dict) -> dict | None:
    return _canon(line.get("summary") if line.get("kind") == "canon" else line.get("canon"))


# ---------------------------------------------------------------- the screen

def table(title: str, found: list[dict]) -> list[str]:
    if not found:
        return [T("turns.title", title=title), "", T("turns.nothing")]
    whole = sum(not t["missing"] for t in found)
    lacks = [(k, n) for k in PARTS if (n := sum(k in t["missing"] for t in found))]
    return [T("turns.title", title=title), "", T("turns.whole", whole=whole, n=len(found)), "",
            T("turns.columns"), "|---|---|---|---|---|---|", *map(_row, found[-LAST:]),
            *([""] * bool(lacks)), *(f"- ⚪ {T('turns.lacks', what=T('turns.part.' + k), n=n)}" for k, n in lacks)]


def _row(t: dict) -> str:
    how = "" if "how" in t["missing"] else f" · {t['action']['mode']} × {t['action']['effort']}"
    more = "".join(f" · --high {name}" for name in (t["action"].get("high") or []))
    energy = f" · ⚡ {short(t['energy'])}" if t["energy"] is not None else ""
    return (f"| v{t['version']} | {_state(t['before'])} | {_recommended(t)} | {', '.join(t['action']['ids']) or '—'}{how}{more}{energy} "
            f"| {_state(t['after'])} | {_rewarded(t['reward'])} |")


def _state(found: dict | None) -> str:
    if not found:
        return "—"
    q, sat, piles = canon_score(_canon(found.get("canon"))), found.get("S"), _dict(found.get("piles"))
    said = [f"🔬 {q:.0%}" if q is not None else "", f"S̄ {sat:.2f}" if _number(sat) else "",
            f"📋 {piles.get('todo')} 🧪 {piles.get('dev')}" if piles else ""]
    return " · ".join(filter(None, said)) or "—"


def _recommended(t: dict) -> str:
    r = t["recommended"]
    if not r:
        return "—"
    mark = {True: " ✅", False: " ↪️", None: ""}[t["followed"]]
    return " ".join([r.get("skill") or T("turns.your_step"), ", ".join(r.get("ids") or [])]).strip() + mark


def _rewarded(r: dict | None) -> str:
    if not r:
        return f"⏳ {T('turns.no_test')}"
    shared = f" · {T('turns.shared', n=r['shared'])}" if r["shared"] > 1 else ""
    moved = f" · 🔬 {r['moved'] * 100:+.1f} pt" if r["moved"] is not None else ""
    return f"{face(r['S'])} {r['S']:.2f} (v{r['version']}){moved}{shared}"
