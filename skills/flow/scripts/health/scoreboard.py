"""The scoreboard, for flow.py (T45): the line of a batch, the canon of a batch and of a release, and the quadrant. It runs
canon_stats and keeps its lines through ledger.py; it knows nothing of the plan and never imports flow.py."""
from __future__ import annotations

import datetime as dt
import json
import re
import subprocess
import sys
from pathlib import Path

from ledger.energy import cost, moment, skills_tokens
from sources.gitwatch import git
from sources.lang import T
from ledger.ledger import keep_line, ledger_lines
from health.satisfaction import face, satisfaction

FLOW = Path(__file__).resolve().parents[2]


def ledger(p, now: dict, base: str, ids: list[str], model: str, tests: str, kind: str,
           hostile: dict[str, int] | None = None, how: dict | None = None) -> dict:
    """`how` is how the batch was built: its mode, its effort and the flags that were on (F3)."""
    repo = p.root
    head = git(repo, "rev-parse", "--short=7", "HEAD")
    stat = git(repo, "diff", "--shortstat", f"{base}..HEAD") or ""
    num = lambda word: int(m[1]) if (m := re.search(rf"(\d+) {word}", stat)) else 0
    at = dt.datetime.now().astimezone().isoformat(timespec="milliseconds")  # as an answer keeps its own: the cost ends here
    line = {
        "at": at, "project": p.title, "kind": kind, "version": now["version"], "ids": ids,
        "model": model, "flow": (FLOW / "VERSION").read_text().strip() if (FLOW / "VERSION").is_file() else "?",
        "base": base, "head": head,
        "commits": int(git(repo, "rev-list", "--count", f"{base}..HEAD") or 0),
        "files": num("files? changed"), "insertions": num("insertions?"), "deletions": num("deletions?"),
        "tests": tests, "skills_tokens": skills_tokens(), **(how or {}),
    }
    before = [moment(l.get("at")) for l in ledger_lines(p) if l.get("kind") in ("feature", "release")]
    start = moment(git(repo, "show", "-s", "--format=%cI", f"{base}^{{commit}}"))
    spent = cost([p.root, p.home, p.root.resolve(), p.home.resolve()], start, moment(at),
                 max((t for t in before if t), default=None)) if start else None
    if spent:
        line["cost"] = spent
    if hostile is not None:
        line["hostile"] = hostile
    if kind == "feature":
        line["why"], line["objects"], line["unread"] = feature_canon(p, line)  # for the screen of now, never kept
    keep_line(p, {k: v for k, v in line.items() if k not in ("why", "objects", "unread")})
    return line


def remedy_line(p, release, version, level: int, remedy: str, said: str) -> dict:
    """What the author answered to the first remedy of the doctor (F167), for the release it was asked of: its name is
    what the answer is found by, since a release measured again after its corrections is at another version."""
    return keep_line(p, {"at": dt.datetime.now().astimezone().isoformat(timespec="seconds"), "project": p.title,
                         "kind": "remedy", "release": release, "version": version, "level": level, "remedy": remedy,
                         "answer": said})


# The canon block's measures, from the most solid to the softest (the solidity 1 to 5 is their only weight),
# as the table "Solidez e zonas" of canon/references/principles.md (F33, T29):
# (summary field, principle, better "down" or "up", unit, solidity, the green bound, the red bound); the name of
# each is the text `measure.<field>` of the language (T80). Going down, a value up to green is 🟢 and above red is 🔴;
# going up, from green is 🟢 and below red is 🔴; between them, 🟡.
CANON_MEASURES = [
    ("module_cycles", "C1", "down", "n", "●●●●●", 0, 0),
    ("modules_in_cycles", "C1", "down", "n", "●●●●●", 0, 0),
    ("propagation_cost", "C1", "down", "%", "●●●○○", 0.10, 0.30),
    ("cross_package_commit_ratio", "C1", "down", "%", "●●●○○", 0.20, 0.50),
    ("complexity_excess_over_10", "C4", "down", "n", "●●●○○", 50, 300),
    ("reached_by_tests_ratio", "C2", "up", "%", "●●○○○", 0.80, 0.60),
    ("file_excess_over_4k_tokens", "C5", "down", "k", "●●○○○", 5000, 30000),
    ("dead_candidates", "C8", "down", "n", "●●○○○", 0, 5),
    ("closure_tokens_median", "C5", "down", "k", "●○○○○", 10000, 25000),
    ("closure_tokens_p90", "C5", "down", "k", "●○○○○", 25000, 50000),
]


def measure_name(field: str) -> str:
    return T(f"measure.{field}")


def measure_canon(p, since: str | None = None) -> dict:
    """canon_stats over the project's repo: ~1 s and no model tokens. It runs as a program and its JSON is all
    the two share, never an import (T43). When it fails, the error is the last line it wrote. `since`: where the batch
    started, so that `objects` names only what it made (F239)."""
    script = FLOW.parent / "canon" / "scripts" / "canon_stats.py"
    out = subprocess.run([sys.executable, str(script), str(p.root), *(["--since", since] if since else [])], capture_output=True, encoding="utf-8",
                         errors="replace")
    if out.returncode:
        raise RuntimeError((out.stderr.strip().splitlines() or ["canon_stats failed"])[-1])
    return json.loads(out.stdout)


def last_canon(p, but: str | None = None) -> dict | None:
    """The last canon of the ledger; with `but`, of a release other than that one (F38): a release measured
    again compares with the release before it, never with itself."""
    return next((l for l in reversed(ledger_lines(p)) if l.get("kind") == "canon" and l.get("release") != but), None)


def canon(p, now: dict, release: str) -> tuple[dict, dict | None]:
    """The canon of a release (F11): canon_stats over the project's repo, one `kind: canon` line in the
    ledger, and the canon line before it, to compare."""
    data = measure_canon(p)
    prev = last_canon(p, but=release)
    line = {
        "at": dt.datetime.now().astimezone().isoformat(timespec="seconds"),
        "project": p.title, "kind": "canon", "release": release, "version": now["version"],
        "flow": (FLOW / "VERSION").read_text().strip() if (FLOW / "VERSION").is_file() else "?",
        "head": git(p.root, "rev-parse", "--short=7", "HEAD"),
        "languages": data["graph"]["languages_analyzed"],
        "summary": data["summary"],
    }
    if data["graph"].get("blind_spots"):
        line["blind_spots"] = data["graph"]["blind_spots"]
    return keep_line(p, line), prev


UNREAD = ("scripts", "opened", "git")  # why something was not read: the text `canon.unread.<why>` of the language


def blind_spots(line: dict) -> list[dict]:
    """What the canon of a release could not see (F186): the language, the file it did not find and the measures that
    may be wrong. A line written before it, or one a hand broke, has none."""
    found = line.get("blind_spots")
    return [b for b in found if isinstance(b, dict) and isinstance(b.get("language"), str) and isinstance(b.get("file"), str)
            and isinstance(b.get("measures"), list)] if isinstance(found, list) else []


def blind_lines(line: dict) -> list[str]:
    """One line per thing the canon did not read, with the measures it may have wrong, or has none for (F249), in the order of
    the block. One that could change no measure says nothing."""
    out = []
    for b in blind_spots(line):
        names = ", ".join(measure_name(m[0]) for m in CANON_MEASURES if m[0] in b["measures"] and m[0] not in SAME_FACT)
        text = f"canon.unread.{b['why']}" if b.get("why") in UNREAD else "canon.blind"
        if names or text == "canon.blind":
            out.append(T(text, file=b["file"], language=b["language"], names=names, reason=b.get("reason")))
    return out


def small_lines(line: dict) -> list[str]:
    """Why a measure was set aside by the size of the project; said where a remedy could be asked, not at each batch."""
    summary = line.get("summary")
    return [T("canon.small", n=summary["source_files"], name=measure_name(k), least=FEW) for k in too_small(summary)]


# Under this many code files the propagation says how few they are, and not how they depend on each other: a file that reaches 3 others, as
# in any small project in order, is over the green bound until they are 30 (F257; what was measured is in canon/references/principles.md).
FEW = 30


def too_small(summary: dict | None) -> set:
    """The measures that say nothing in a project of so few files: the number is shown, and neither counts nor asks for anything."""
    found = summary or {}
    files, x = found.get("source_files"), found.get("propagation_cost")
    green = next(m[5] for m in CANON_MEASURES if m[0] == "propagation_cost")
    return {"propagation_cost"} if files is not None and x is not None and files < FEW and x > green else set()


def left_out(line: dict) -> set:
    """The measures of this canon that are no green, no red and no part of the score."""
    return not_read(line) | too_small(line.get("summary"))


def not_read(line: dict) -> set:
    """The measures of this canon with no value because of something not read, and not because there is nothing to measure."""
    return {m for b in blind_spots(line) for m in b["measures"] if isinstance(m, str) and (line.get("summary") or {}).get(m) is None}


def _measure(x, unit: str = "n") -> str:
    """A measure as people write it: tokens in k, ratios in %, counts whole."""
    if x is None:
        return "—"
    if unit == "k":
        return f"{int(x / 100 + 0.5) / 10:.1f}k"
    if unit == "%":
        return f"{round(x * 100)}%"
    return str(round(x)) if isinstance(x, float) else str(x)


def zone(x, good: str, green, red) -> str:
    if x is None:
        return ""
    if good == "down":
        return "🟢" if x <= green else "🔴" if x > red else "🟡"
    return "🟢" if x >= green else "🔴" if x < red else "🟡"


# The canon's score Q (F34): each measure's health z between 0 (at red) and 1 (at green), averaged by the
# solidity. "módulos em ciclo" is the same fact as "ciclos" and stays out of the sum, so a cycle counts once.
# A change smaller than CANON_EPS is noise: the score stayed (the dead band of the theory, "O placar").
CANON_EPS = 0.01
SAME_FACT = {"modules_in_cycles"}


def health(x, good: str, green, red) -> float | None:
    if x is None:
        return None
    if green == red:
        return 1.0 if (x <= green if good == "down" else x >= green) else 0.0
    z = (red - x) / (red - green)
    return max(0.0, min(1.0, z))


def canon_score(summary: dict | None, over: set | None = None) -> float | None:
    """`over`: only these measures, so two scores compare over the measures both have (T36: a measure
    added later is missing from the lines before it)."""
    num = den = 0.0
    for k, _, good, _, solid, green, red in CANON_MEASURES:
        z = health((summary or {}).get(k), good, green, red)
        if z is None or k in SAME_FACT or k in too_small(summary) or (over is not None and k not in over):
            continue
        w = solid.count("●")
        num, den = num + w * z, den + w
    return num / den if den else None


def measured(*summaries: dict | None) -> set:
    """The measures every one of these summaries has a value for."""
    return {m[0] for m in CANON_MEASURES if all((s or {}).get(m[0]) is not None and m[0] not in too_small(s) for s in summaries)}


def score_line(q: float | None, before: float | None, same: tuple | None = None, new: list | None = None) -> str:
    """The score in one line, with its trend since the release before; never a goal of the agent. `same`:
    the two scores over the measures both lines have, which are the two it shows and compares (F59); `new`:
    the measures the line before lacked, named with the score that counts them, so a measure added since is
    no trend (T36)."""
    if q is None:
        return T("canon.score_none")
    if before is None:
        return T("canon.score", q=f"{q:.0%}")
    a, b = same if same and None not in same else (q, before)
    trend = "=" if abs(a - b) < CANON_EPS else f"▲ {T('canon.better')}" if a > b else f"▼ {T('canon.worse')}"
    return (T("canon.score_trend", a=f"{a:.0%}", b=f"{b:.0%}", trend=trend)
            + (T("canon.not_compared", names=", ".join(new), q=f"{q:.0%}") if new else ""))


def canon_block(what: str, version: str, summary: dict, prev: dict | None, unread: set = frozenset()) -> list[str]:
    """The canon block (F32, F33): one shape, whatever happened, when a release is composed. The
    measures from the most solid to the softest, before → now with the zone of now, and the trend since
    the release before, judged by the principle: ▲ worse, ▼ better, = the same. It is pasted as it prints,
    right above the 🔒 line of the report; the rows that got worse are the canon's notes for /test-notes.
    The solidity prints on the first row of its group only (F37), so each weight reads as one merged cell. `unread`: the
    measures left out, which are no green (F249, F257)."""
    since = T("canon.since", release=prev.get("release"), version=prev.get("version")) if prev else T("canon.first")
    aside = unread | (left_out(prev) if prev else set())  # a measure out of the count, now or before, went nowhere
    rows, trend, zones, last = [], {"worse": 0, "better": 0, "same": 0}, {"🟢": 0, "🟡": 0, "🔴": 0}, None
    for k, _, good, unit, solid, green, red in CANON_MEASURES:
        a, b = (prev or {}).get("summary", {}).get(k), summary.get(k)
        z = "⚪" if k in unread else zone(b, good, green, red)
        zones[z] = zones.get(z, 0) + 1
        if k in aside or a is None or b is None or _measure(a, unit) == _measure(b, unit):  # as the block shows them (F39)
            how, cell = "same", "="
        else:
            up = b > a
            how = "better" if up == (good == "up") else "worse"
            cell = f"{'▲' if up else '▼'} {T('canon.' + how)}"
        trend[how] += 1
        rows.append(f"| {solid if solid != last else ''} | {measure_name(k)} | {_measure(a, unit)} → {_measure(b, unit)} {z} | {cell} |")
        last = solid
    return [f"#### 🔬 Canon · {what} · v{version} · {since}", "",
            T("canon.counts", worse=trend["worse"], better=trend["better"], same=trend["same"],
              green=zones["🟢"], yellow=zones["🟡"], red=zones["🔴"]), "",
            _score_line(summary, prev.get("summary") if prev else None) + unread_said(unread), "",
            T("canon.columns"), "|:-:|---|--:|:-:|", *rows]


def unread_said(unread: set) -> str:
    """Beside a score: how many measures it goes without, so that it never passes for a whole one."""
    n = len(unread & {m[0] for m in CANON_MEASURES} - SAME_FACT)
    return f" · ⚪ {T('canon.unread', n=n)}" if n else ""


def _score_line(now: dict, before: dict | None) -> str:
    if before is None:
        return score_line(canon_score(now), None)
    both = measured(now, before)
    new = [measure_name(m[0]) for m in CANON_MEASURES if m[0] in measured(now) - both]
    return score_line(canon_score(now), canon_score(before), (canon_score(now, both), canon_score(before, both)), new)


def canon_delta(line: dict, prev: dict | None) -> list[str]:
    """The block of a release's canon line, against the release before."""
    blind = blind_lines(line) + small_lines(line)
    return canon_block(line["release"], line["version"], line["summary"], prev, left_out(line)) + ([""] + blind if blind else [])


def feature_canon(p, line: dict) -> tuple[str | None, dict, dict]:
    """The canon at the end of a batch (F32): measured now and kept in the batch's ledger line, for the block of the turn
    (F142). A repo canon_stats cannot read: why, instead. What the batch left out of the principles of the tree
    (F239), and what was not read, as the line of a release has it (F249)."""
    try:
        data = measure_canon(p, line["base"])
    except Exception as e:  # the canon never stops the batch: it is a measure, not a gate
        return str(e) or type(e).__name__, {}, {}
    summary = data["summary"]
    line["canon"] = {m[0]: summary.get(m[0]) for m in CANON_MEASURES}
    for k in ("source_files", "funcs_complexity_over_10", "files_over_4k_tokens"):  # the size (F257), and the series before T36 and F54
        line["canon"][k] = summary.get(k)
    return None, data["objects"], {"summary": summary, "blind_spots": data["graph"].get("blind_spots")}


# The quadrant of a release (F36): a portrait, which decides nothing: what a release in the debt asks for is said by
# the doctor (F167). The satisfaction of its tests (high from SAT_HIGH) against where the score
# of the canon went since the release before (a change under CANON_EPS stayed). The goal is the corner (1, 1);
# ρ = 1 − D is how close the release got (the theory, "O estado do projeto").
SAT_HIGH = 0.5
# One chip each, an emoji and a word that blames nobody (F91); what each means is the legend of /flow and of the
# cheat sheet, never the table. Here its key; `chip` gives it as the language writes it (T80).
QUADRANTS = {("high", "up"): "healthy", ("high", "same"): "stable", ("high", "down"): "debt",
             ("low", "up"): "noise", ("low", "same"): "align", ("low", "down"): "critical"}


def chip(key: str) -> str:
    return T(f"chip.{key}")


def release_canons(p) -> list[dict]:
    """The canon of each release, oldest first: one measured twice counts by its last measure, and takes its place."""
    by = {}
    for l in ledger_lines(p):
        if l.get("kind") == "canon":
            by.pop(l.get("release"), None)
            by[l.get("release")] = l
    return list(by.values())


def quadrants(p, last: int = 3) -> list[dict]:
    """The last releases of the ledger in the quadrant, oldest first, each with its score, its change, S̄
    and ρ. A release measured twice counts by its last canon."""
    rows, prev = [], None
    for l in release_canons(p):
        name = l.get("release")
        now = l.get("summary")
        q, sat = canon_score(now), satisfaction(p, upto=l.get("version"))
        row = {"release": name, "version": l.get("version"), "Q": q, "dQ": None, "S": sat and sat["S"],
               "rho": None, "quadrant": None, "unread": sorted(left_out(l))}
        if q is not None and prev is not None:
            both = measured(now, prev)  # a measure added since is no change (T36)
            a, b = canon_score(now, both), canon_score(prev, both)
            row["dQ"] = a - b if a is not None and b is not None else None
        if q is not None and row["S"] is not None:
            row["rho"] = 1 - (((1 - row["S"]) ** 2 + (1 - q) ** 2) / 2) ** 0.5
            if row["dQ"] is not None:
                move = "same" if abs(row["dQ"]) < CANON_EPS else "up" if row["dQ"] > 0 else "down"
                row["quadrant"] = chip(QUADRANTS[("high" if row["S"] >= SAT_HIGH else "low", move)])
        rows.append(row)
        prev = now if q is not None else prev
    return rows[-last:]


def quadrant_table(rows: list[dict]) -> list[str]:
    pct = lambda x: "—" if x is None else f"{x:.0%}"
    out = [T("quadrant.columns"), "|---|:-:|:-:|:-:|:-:|---|"]
    for r in rows:
        dq = "—" if r["dQ"] is None else f"{r['dQ'] * 100:+.1f} pt"
        s = "—" if r["S"] is None else f"{face(r['S'])} {r['S']:.2f}"
        out.append(f"| v{r['version']} {r['release']} | {pct(r['Q'])}{unread_said(set(r['unread']))} | {dq} | {s} | {pct(r['rho'])} | {r['quadrant'] or '—'} |")
    return out
