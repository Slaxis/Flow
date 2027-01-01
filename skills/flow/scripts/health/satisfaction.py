"""What the hand test of the author says, in numbers: the notes of a triage counted, the satisfaction of a test and of the
last ones, and the quality of the instructions of the repo. It never reads the canon."""
from __future__ import annotations

import datetime as dt
from pathlib import Path

from sources.gitwatch import git
from sources.lang import FALLBACK, T, key_of, read
from ledger.ledger import ledger_lines

FLOW = Path(__file__).resolve().parents[2]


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
              conflicts: int, rcs: dict | None = None, asked: dict | None = None) -> tuple[dict, dict | None]:
    """The hand test of a version (F20): the fates of its triage and the kinds of its work (F49), in the `kind: notes`
    line the ledger will keep, with the satisfaction S_t, and the notes line before it, to compare. It writes nothing (F242). The findings of the
    hostile review the author accepted while building, since the last test, come in as corrections already `fixed`.
    The canon's notes never come in here. `rcs` is the verdict of each library the project uses at an rc (F111).
    `asked`: the items of the plan that enter the round of fixes, when the triage names them: its corrections
    (`round`, F257) and its small `ideas` (F258), which count as the expansions they are."""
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
        "flow": (FLOW / "VERSION").read_text().strip() if (FLOW / "VERSION").is_file() else "?",
        "notes": sum(fates.values()), "fates": fates, **t, "hostile": kinds.get("hostile", 0) + fixed, "fixed": fixed,
        "satisfaction": None if s is None else round(s, 3), "conflicts": conflicts,
        **({"rcs": rcs} if rcs else {}), **(asked or {}),
        **({"head": head} if (head := git(p.root, "rev-parse", "HEAD")) else {}),  # the commit it was typed at: what was tested (F256)
    }
    return line, prev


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
