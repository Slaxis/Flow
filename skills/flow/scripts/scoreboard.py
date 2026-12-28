"""The scoreboard, for flow.py (T45): the ledger, the canon of a batch and of a release, the satisfaction of the
hand tests and the quadrant. It reads and writes the ledger and runs canon_stats; it knows nothing of
the plan and never imports flow.py."""
from __future__ import annotations

import codecs
import datetime as dt
import json
import re
import subprocess
import sys
from pathlib import Path

from energy import cost, moment, skills_tokens, weighed
from gitwatch import git, keep_out_of_git
from lang import FALLBACK, T, key_of, name as said_as, read

HERE = Path(__file__).resolve().parent


# What a batch keeps of its hostile reviews (F52): the bugs with a red test in what the batch wrote, those that were
# there before it, those already on the list that came back (F88), the hypotheses, the design questions, the findings
# the author accepted, the items it put in the plan (F144), and what they cost.
REVIEWED = ("bugs", "old", "known", "hypotheses", "questions", "accepted", "items", "tokens")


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
        "model": model, "flow": (HERE.parent / "VERSION").read_text().strip() if (HERE.parent / "VERSION").is_file() else "?",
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
        line["why"] = feature_canon(p, line)
    keep_line(p, {k: v for k, v in line.items() if k != "why"})
    return line


def keep_line(p, line: dict) -> dict:
    """One more line of the ledger, which never enters git."""
    path = p.home / p.cfg.get("ledger", ".claude/flow-ledger.jsonl")
    path.parent.mkdir(parents=True, exist_ok=True)
    glued = path.is_file() and path.stat().st_size and not path.read_bytes().endswith((b"\n", b"\r"))
    with path.open("a", encoding="utf-8") as f:
        # an editor may have saved it with no line break at the end: the new line would be lost with the last one (F135)
        f.write(("\n" if glued else "") + json.dumps(line, ensure_ascii=False, default=int) + "\n")
    keep_out_of_git(path)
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


def ledger_lines(p) -> list[dict]:
    return read_ledger(p)[0]


# The counts of a hand test, which are summed over the lines: one that is no number would stop every header.
COUNTED = ("approve", "expand", "correct", "demand", "fixed", "conflicts")


def read_ledger(p) -> tuple[list[dict], list[int]]:
    """The lines of the ledger, and the numbers of those nobody can read (F135): the file may have been edited by hand,
    so each line stands alone, in bytes. One in another encoding, cut in half, that is no object or with a count that is no
    number is left out, and the header says which; the file is never changed by reading it."""
    path = p.home / p.cfg.get("ledger", ".claude/flow-ledger.jsonl")
    if not path.is_file():
        return [], []
    raw = path.read_bytes().removeprefix(codecs.BOM_UTF8).replace(b"\r\n", b"\n").replace(b"\r", b"\n")
    out, unread = [], []
    for n, line in enumerate(raw.split(b"\n"), 1):
        if not line.strip(b" \t\0"):
            continue
        try:
            found = json.loads(line.decode("utf-8"))
        except ValueError:  # not UTF-8, or not JSON
            found = None
        if not isinstance(found, dict) or not all(isinstance(found.get(k, 0), (int, float)) for k in COUNTED):
            unread.append(n)
            continue
        if isinstance(found.get("cost"), dict):
            found["cost"] = weighed(found["cost"])
        if isinstance(found.get("fates"), dict):
            found["fates"] = by_key("fates", found["fates"])  # a line written before T80 names them in Portuguese
        out.append(found)
    return out, unread


def unread_line(p) -> str | None:
    """What the header says of the lines of the ledger that were left out."""
    unread = read_ledger(p)[1]
    if not unread:
        return None
    return "- ⚠️ " + T("header.unread", n=len(unread), which=", ".join(map(str, unread[:5])) + ("…" if unread[5:] else ""),
                      path=p.cfg.get("ledger", ".claude/flow-ledger.jsonl"))


def measure_canon(p) -> dict:
    """canon_stats over the project's repo: ~1 s and no model tokens. It runs as a program and its JSON is all
    the two share, never an import (T43). When it fails, the error is the last line it wrote."""
    script = HERE.parent.parent / "canon" / "scripts" / "canon_stats.py"
    out = subprocess.run([sys.executable, str(script), str(p.root)], capture_output=True, encoding="utf-8",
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
        "flow": (HERE.parent / "VERSION").read_text().strip() if (HERE.parent / "VERSION").is_file() else "?",
        "head": git(p.root, "rev-parse", "--short=7", "HEAD"),
        "languages": data["graph"]["languages_analyzed"],
        "summary": data["summary"],
    }
    if data["graph"].get("blind_spots"):
        line["blind_spots"] = data["graph"]["blind_spots"]
    return keep_line(p, line), prev


def blind_spots(line: dict) -> list[dict]:
    """What the canon of a release could not see (F186): the language, the file it did not find and the measures that
    may be wrong. A line written before it, or one a hand broke, has none."""
    found = line.get("blind_spots")
    return [b for b in found if isinstance(b, dict) and isinstance(b.get("language"), str) and isinstance(b.get("file"), str)
            and isinstance(b.get("measures"), list)] if isinstance(found, list) else []


def blind_lines(line: dict) -> list[str]:
    """One line per file the canon did not find, with the measures it may have wrong, in the order of the block."""
    return [T("canon.blind", file=b["file"], language=b["language"],
              names=", ".join(measure_name(m[0]) for m in CANON_MEASURES if m[0] in b["measures"] and m[0] not in SAME_FACT))
            for b in blind_spots(line)]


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
        if z is None or k in SAME_FACT or (over is not None and k not in over):
            continue
        w = solid.count("●")
        num, den = num + w * z, den + w
    return num / den if den else None


def measured(*summaries: dict | None) -> set:
    """The measures every one of these summaries has a value for."""
    return {m[0] for m in CANON_MEASURES if all((s or {}).get(m[0]) is not None for s in summaries)}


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


def canon_block(what: str, version: str, summary: dict, prev: dict | None) -> list[str]:
    """The canon block (F32, F33): one shape, whatever happened, when a release is composed. The
    measures from the most solid to the softest, before → now with the zone of now, and the trend since
    the release before, judged by the principle: ▲ worse, ▼ better, = the same. It is pasted as it prints,
    right above the 🔒 line of the report; the rows that got worse are the canon's notes for /test-notes.
    The solidity prints on the first row of its group only (F37), so each weight reads as one merged cell."""
    since = T("canon.since", release=prev.get("release"), version=prev.get("version")) if prev else T("canon.first")
    rows, trend, zones, last = [], {"worse": 0, "better": 0, "same": 0}, {"🟢": 0, "🟡": 0, "🔴": 0}, None
    for k, _, good, unit, solid, green, red in CANON_MEASURES:
        a, b = (prev or {}).get("summary", {}).get(k), summary.get(k)
        z = zone(b, good, green, red)
        zones[z] = zones.get(z, 0) + 1
        if a is None or b is None or _measure(a, unit) == _measure(b, unit):  # as the block shows them (F39)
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
            _score_line(summary, prev.get("summary") if prev else None), "",
            T("canon.columns"), "|:-:|---|--:|:-:|", *rows]


def _score_line(now: dict, before: dict | None) -> str:
    if before is None:
        return score_line(canon_score(now), None)
    both = measured(now, before)
    new = [measure_name(m[0]) for m in CANON_MEASURES if m[0] in measured(now) - both]
    return score_line(canon_score(now), canon_score(before), (canon_score(now, both), canon_score(before, both)), new)


def canon_delta(line: dict, prev: dict | None) -> list[str]:
    """The block of a release's canon line, against the release before."""
    blind = blind_lines(line)
    return canon_block(line["release"], line["version"], line["summary"], prev) + ([""] + blind if blind else [])


def feature_canon(p, line: dict) -> str | None:
    """The canon at the end of a batch (F32): measured now and kept in the batch's ledger line, for the block of the turn
    (F142). A repo canon_stats cannot read: why, instead."""
    try:
        summary = measure_canon(p)["summary"]
    except Exception as e:  # the canon never stops the batch: it is a measure, not a gate
        return str(e) or type(e).__name__
    line["canon"] = {m[0]: summary.get(m[0]) for m in CANON_MEASURES}
    for k in ("funcs_complexity_over_10", "files_over_4k_tokens"):  # the series before T36 and F54
        line["canon"][k] = summary.get(k)
    return None


# The fates of the triage of /test-notes, and what each is for the satisfaction (F20): an approval, work to build
# (a demand, whose kind says if it counts against), or neither.
# Each is a key: how a language calls it is in its file (`fates`), and a name of any language is read (T80).
FATES = {
    "approved": "approve",
    "added": "demand", "changed": "demand", "adapted": "demand",
    "merged": "neutral", "removed": "neutral", "planned": "neutral", "exists": "neutral",
    "answered": "neutral", "decision": "neutral",
}


# The kinds of a note that becomes work (F49, decision 0013), in the order they print. `hostile` is a finding of the
# hostile review the author accepts: a correction, kept apart so the ones they met alone can be counted.
KINDS = ("correction", "expansion", "hostile")


def by_key(group: str, found: dict) -> dict:
    """A count by name as a count by key: a name of any language, or the key itself; one nobody knows stays."""
    out: dict = {}
    for name, n in found.items():
        key = key_of(group, str(name)) or name
        out[key] = out.get(key, 0) + n if isinstance(n, int) and isinstance(out.get(key, 0), int) else n
    return out


def counts(text: str, names, what: str, group: str | None = None) -> dict[str, int]:
    """`name=count,...`, only with the names given; the same name twice adds up. With `group`, a name is read in
    any language and counted by its key."""
    out: dict[str, int] = {}
    for part in filter(None, (x.strip() for x in text.split(","))):
        name, _, n = part.partition("=")
        name = name.strip().lower()
        name = (key_of(group, name) or name) if group else name
        if name not in names or not n.strip().isdigit():
            said = [read(FALLBACK)[group][k] for k in names] if group else names
            raise ValueError(f"{part!r}: the {what} are {', '.join(said)}, each as name=count")
        out[name] = out.get(name, 0) + int(n)
    return out


def parse_notes(fates: str, kinds: str) -> tuple[dict[str, int], dict[str, int]]:
    """The fates of a triage and the kind of each note that became work: the two must add up to the same."""
    f, k = counts(fates, FATES, "fates", "fates"), counts(kinds, KINDS, "kinds", "kinds")
    work = sum(n for name, n in f.items() if FATES[name] == "demand")
    if sum(k.values()) != work:
        raise ValueError(f"{work} notes became work (added, changed, adapted) and --kinds names {sum(k.values())}: "
                         "say what each one is, as correction=1,expansion=2")
    return f, k


def tally(*lines: dict) -> dict[str, int]:
    """Approvals, expansions and corrections of these notes lines; `untyped`, the demands of the lines written
    before the kinds existed, which count against as they did."""
    out = {"approve": 0, "expand": 0, "correct": 0, "untyped": 0}
    for l in lines:
        out["approve"] += l.get("approve", 0)
        out["expand"] += l.get("expand", 0)
        out["correct"] += l.get("correct", 0)
        out["untyped"] += 0 if "correct" in l else l.get("demand", 0)
    return out


def score(t: dict[str, int]) -> float | None:
    """S = (a + x) / (a + x + c): only a correction lowers it."""
    good, bad = t["approve"] + t["expand"], t["correct"] + t["untyped"]
    return good / (good + bad) if good + bad else None


def tally_line(t: dict[str, int]) -> str:
    parts = [f"🟢 {T('sat.approval', n=t['approve'])}", f"🔵 {T('sat.expansion', n=t['expand'])}",
             f"🔴 {T('sat.correction', n=t['correct'])}"]
    return " · ".join(parts + ([f"⚪ {T('sat.untyped', n=t['untyped'])}"] if t["untyped"] else []))


def hand_test(p, now: dict, version: str, fates: dict[str, int], kinds: dict[str, int],
              conflicts: int, rcs: dict | None = None) -> tuple[dict, dict | None]:
    """The hand test of a version (F20): the fates of its triage and the kinds of its work (F49), one `kind: notes`
    line in the ledger with the satisfaction S_t, and the notes line before it, to compare. The findings of the
    hostile review the author accepted while building, since the last test, come in as corrections already `fixed`.
    The canon's notes never come in here. `rcs` is the verdict of each library the project uses at an rc (F111)."""
    past = ledger_lines(p)
    last = max((i for i, l in enumerate(past) if l.get("kind") == "notes"), default=-1)
    prev = past[last] if last >= 0 else None
    fixed = sum((l.get("hostile") or {}).get("accepted", 0) for l in past[last + 1:] if l.get("kind") == "feature")
    t = {"approve": sum(n for f, n in fates.items() if FATES[f] == "approve"), "expand": kinds.get("expansion", 0),
         "correct": kinds.get("correction", 0) + kinds.get("hostile", 0) + fixed}
    s = score({**t, "untyped": 0})
    line = {
        "at": dt.datetime.now().astimezone().isoformat(timespec="seconds"),
        "project": p.title, "kind": "notes", "version": version or now["version"],
        "flow": (HERE.parent / "VERSION").read_text().strip() if (HERE.parent / "VERSION").is_file() else "?",
        "notes": sum(fates.values()), "fates": fates, **t, "hostile": kinds.get("hostile", 0) + fixed, "fixed": fixed,
        "satisfaction": None if s is None else round(s, 3), "conflicts": conflicts,
        **({"rcs": rcs} if rcs else {}),
    }
    return keep_line(p, line), prev


def to_correct(line: dict) -> int:
    """The corrections a test left to build: what holds the release. One fixed before the test holds nothing."""
    t = tally(line)
    return t["correct"] + t["untyped"] - line.get("fixed", 0)


# One face per fifth of the satisfaction, from 0 to 1 (F28).
FACES = ("😞", "🙁", "😐", "🙂", "😄")


def face(s: float) -> str:
    return FACES[min(int(s * len(FACES)), len(FACES) - 1)]


# The satisfaction of the last tests, pooled (F35): the counts summed over the last SAT_WINDOW
# notes lines, so a test of one note weighs one note, never a whole test.
SAT_WINDOW = 3


def _vkey(v) -> tuple:
    return tuple(int(x) if x.isdigit() else 0 for x in str(v).lstrip("vV").split("."))


def satisfaction(p, upto: str | None = None) -> dict | None:
    return pooled(ledger_lines(p), upto)


def pooled(lines: list[dict], upto: str | None = None) -> dict | None:
    """S̄ of the last tests; with `upto`, of the last tests of that version and the ones before it. A test with no
    approval, expansion or correction (only questions) has no score, and takes no place among them (F203)."""
    last = [l for l in lines if l.get("kind") == "notes" and score(tally(l)) is not None
            and (upto is None or _vkey(l.get("version")) <= _vkey(upto))][-SAT_WINDOW:]
    t = tally(*last)
    s = score(t)
    return None if s is None else {"S": s, **t, "tests": len(last)}


def satisfaction_line(sat: dict | None) -> str | None:
    if sat is None:
        return None
    n = sat["tests"]
    return f"{face(sat['S'])} S̄ = {sat['S']:.2f} · {T('sat.last_tests', n=n)}: {tally_line(sat)}"


# The quality of the instructions of a repo (F21, decision 0016): never of a person. Each triage is one look y_t,
# the share of its notes with no noise (one the plan already had, one merged into another, a conflict); the
# estimate follows it, q ← q + α (y − q), with a gain α = n / (n + Q_GAIN) that grows with the notes of the
# triage. It starts low, at Q_START: Flow takes every instruction as one to sharpen until the triages show
# otherwise. A note on something that already works and was not seen (`exists`) is Flow's, not noise.
Q_START, Q_GAIN = 0.3, 5
NOISE = ("planned", "merged")


def instruction_quality(p) -> dict:
    q, prev, tests, notes, noisy = Q_START, None, 0, 0, 0
    for l in ledger_lines(p):
        if l.get("kind") != "notes":
            continue
        fates = l.get("fates") or {}
        n = l.get("notes", sum(fates.values())) - fates.get("exists", 0)
        if n <= 0:
            continue
        bad = max(0, min(n, sum(fates.get(f, 0) for f in NOISE) + l.get("conflicts", 0)))
        prev, q = q, q + n / (n + Q_GAIN) * ((n - bad) / n - q)
        tests, notes, noisy = tests + 1, notes + n, noisy + bad
    return {"q": q, "before": prev, "triages": tests, "notes": notes, "noisy": noisy}


def quality_line(r: dict) -> str:
    if not r["triages"]:
        return T("quality.start", q=f"{r['q']:.2f}")
    b = r["before"]
    arrow = "=" if abs(r["q"] - b) < 0.005 else "▲" if r["q"] > b else "▼"
    return T("quality.line", q=f"{r['q']:.2f}", arrow=arrow, triages=T("quality.triages", n=r["triages"]),
             notes=r["notes"], noisy=r["noisy"])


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
               "rho": None, "quadrant": None}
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
        out.append(f"| v{r['version']} {r['release']} | {pct(r['Q'])} | {dq} | {s} | {pct(r['rho'])} | {r['quadrant'] or '—'} |")
    return out


def notes_line(line: dict, prev: dict | None) -> str:
    s, t = line["satisfaction"], tally(line)
    head = (T("notes.head", face=face(s), s=f"{s:.2f}", tally=tally_line(t), moved=f"{t['expand'] / sum(t.values()):.0%}")
            if s is not None else T("notes.none"))
    head += T("notes.conflicts", n=line["conflicts"])
    if prev is None:
        return head + T("notes.first")
    b = prev.get("satisfaction")
    if s is None or b is None:
        return head + T("notes.no_compare", version=prev.get("version"))
    arrow = "▲" if s > b else "▼" if s < b else "="
    return head + T("notes.before", b=f"{b:.2f}", version=prev.get("version"), arrow=arrow)
