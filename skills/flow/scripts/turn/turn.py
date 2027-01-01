"""The block of a turn (F142): what `flow.py --ledger` prints when a batch closes, and the report opens with. One turn of
the machine takes the project from one version to the next, C_t to C_{t+1} in the theory. Always the same seven rows, in
the order of the turn: a row with nothing to say says so and stays. A light only where the number has something to be read
against. A cell is a title or numbers with an icon, never a sentence (F144). It reads lines of the ledger and writes nothing."""
from __future__ import annotations

import re

from ledger.energy import measured as costed, per_feature, short, unweighed
from sources.lang import T
from health.satisfaction import face, pooled
from health.scoreboard import CANON_EPS, CANON_MEASURES, SAME_FACT, _measure, canon_score, measured, not_read, unread_said

# The energy of a feature against the usual of the project: up to CLOSE times it 🟢, up to FAR times 🟡, above it 🔴. With
# fewer than ENOUGH features measured there is no usual yet.
CLOSE, FAR, ENOUGH = 1.25, 2, 3
TITLE = 40  # what fits of the title of a feature, cut at a word


def _plain(text: str, most: int | None = None) -> str:
    """A text inside a cell: one line, with no bar of the table."""
    text = " ".join(str(text).replace("|", "/").split())
    return text if most is None or len(text) <= most else (text[:most].rsplit(" ", 1)[0].rstrip(" ,;:.") or text[:most]) + "…"


def _big(n: float) -> str:
    """The energy with the two decimals a million needs to be told from the next."""
    return f"{n / 1e6:.2f}M" if n >= 999_500 else short(n)


def _asked(ids: list[str], names: dict) -> str:
    if len(ids) > 3:
        return ", ".join(f"**{i}**" for i in ids)
    return " · ".join(f"**{i}** {_plain(names.get(i) or '', TITLE)}".strip() for i in ids) or T("turn.no_id")


def _changed(line: dict) -> str:
    n = line["files"]
    return f"🟩 +{line['insertions']} 🟥 −{line['deletions']} · 📄 {n}" if n else "📄 0"


def _energy(line: dict, before: list[dict]) -> tuple[str, str]:
    """What this turn cost, and its features against the usual of the others. A feature that comes back (merged after it was
    built, corrected after a test) is read by all it cost so far, as the usual counts it, never by its last turn alone."""
    c = line.get("cost")
    if not c:
        return T("turn.unmeasured"), "⚪"
    ids = set(line["ids"])
    n = max(1, len(ids))
    apiece = T("turn.each", energy=_big(c["energy"] / n)) if n > 1 else ""
    said = f"{_big(c['energy'])}{apiece} · {c['active_minutes']} min"
    if names := unweighed(c):
        said += T("energy.unweighed", models=", ".join(names))
    own = [l for l in costed(before) if ids & set(l["ids"])]
    others = [l for l in before if l not in own]
    whole = c["energy"] + sum(l["cost"]["energy"] for l in own)
    each = whole / max(1, len(ids.union(*(l["ids"] for l in own))))
    alike = per_feature(others, line.get("mode"), line.get("effort"))
    usual = alike if alike and alike[1] >= ENOUGH else per_feature(others)
    again = T("turn.sum", energy=_big(whole)) if own else ""
    if not usual or usual[1] < ENOUGH or not usual[0]:
        return said, f"⚪ {T('turn.no_mean')}{again}"
    times = each / usual[0]
    light = "🟢" if times <= CLOSE else "🟡" if times <= FAR else "🔴"
    off = round(100 * (times - 1))
    return said, f"{light} {f'**{off:+d}%**' if off else T('turn.on_mean')}{again}".replace("-", "−")


def _review(found: dict | None) -> tuple[str, str]:
    if found is None:
        return T("turn.not_run"), "⚪"
    fixed, items = found.get("bugs", 0), found.get("items", 0)
    bugs = fixed + found.get("old", 0) + found.get("known", 0)
    said = f"🔧 {fixed}/{T('turn.bugs', n=bugs)}" if bugs else T("turn.bugs", n=0)
    return said + (f" · 🆕 {T('turn.items', n=items)}" if items else ""), "🟡" if bugs > fixed else "🟢"


def _tests(text: str | None) -> tuple[str, str]:
    m = re.fullmatch(r"(\d+)/(\d+)/(\d+)", (text or "").strip())
    if not m or not int(m[1]) + int(m[2]):
        return T("turn.tests_unsaid") if not m else T("turn.tests_none"), "⚪"
    passed, failed, skipped = map(int, m.groups())
    said = f"{passed} ✅ · {failed} ❌ · {skipped} ⏭️"
    return said, "🔴" if failed else "🟢"


def _canon(line: dict, before: list[dict], why: str | None) -> tuple[str, str]:
    """The score against the turn before, or the release measured since, and what got worse."""
    now = line.get("canon")
    if not now:
        return T("turn.canon_unmeasured", why=_plain(why or T("turn.no_canon"), 80)), "⚪"
    was = next((c for l in reversed(before) if (c := l.get("canon") if l.get("kind") == "feature" else
                                                l.get("summary") if l.get("kind") == "canon" else None)), None)
    both = measured(now, was)
    a, b = canon_score(was, both), canon_score(now, both)
    if a is None or b is None:
        q = canon_score(now)
        return ("—" if q is None else f"{q:.0%}"), f"⚪ {T('turn.first_measure')}"
    moved = [((now[k] > was[k]) == (good == "down"), f"{T('measure.' + k)} {_measure(was[k], unit)} → {_measure(now[k], unit)}")
             for k, _, good, unit, *_ in CANON_MEASURES
             if k in both - SAME_FACT and _measure(was[k], unit) != _measure(now[k], unit)]
    worse = any(bad for bad, _ in moved)
    light = "🔴" if a - b >= CANON_EPS else "🟡" if worse else "🟢"
    first = next((how for bad, how in moved if bad == worse), "=")  # the most solid one that moved; a worse one first
    return f"{a:.0%} → {b:.0%}", f"{light} {first}"


def _pleased(before: list[dict]) -> str:
    """S̄, as everywhere else: of the last tests, pooled."""
    if not any(l.get("kind") == "notes" for l in before):
        return f"S̄ ⚪ {T('turn.no_test')}"
    sat = pooled(before)
    return f"S̄ {face(sat['S'])} {sat['S']:.2f}" if sat else f"S̄ ⚪ {T('turn.no_score')}"


def turn_block(line: dict, before: list[dict], names: dict, why: str | None = None, unread: dict | None = None,
               result: bool = False) -> list[str]:
    """`before`: the ledger as it was when this line was written; `names`: what each id is called in the checklist;
    `why`: what the canon answered when it could not measure; `unread`: what it did not read (F249);
    `result`: for who never programmed, with no canon and no S̄ (F255)."""
    project = _canon(line, before, why)
    left = unread_said(not_read(unread or {}))
    now = line["version"]
    was = next((l["version"] for l in reversed(before) if l.get("kind") in ("feature", "release") and l.get("version")), now)
    rows = [("📥", T("turn.asked"), _asked(line["ids"], names), ""), ("🔨", T("turn.change"), _changed(line), ""),
            ("⚡", T("turn.energy"), *_energy(line, before)), ("🥊", T("turn.review"), *_review(line.get("hostile"))),
            ("🧪", T("turn.tests"), *_tests(line.get("tests"))), ("🔬", T("turn.project"), project[0] + left, project[1].replace("🟢", "⚪") if left else project[1]),
            ("🏄", T("turn.satisfaction"), T("turn.your_turn"), "" if result else _pleased(before))]
    rows = [r for r in rows if not (result and r[0] == "🔬")]
    # the project that moved, by its own title: the wave is of Flow alone (F194)
    title = _plain(line.get("project") or "")
    versions = f"v{was} → v{now}" if was != now else f"v{now}"
    return [f"| | | {f'{title} · ' if title else ''}{versions} | |", "|:-:|---|---|---|",
            *(f"| {' | '.join(r)} |" for r in rows)]


def object_lines(found: dict) -> list[str]:
    """The principles of the tree (F239), under the block: each file the batch left with more than one object, and each
    folder it left mixing subjects. A batch that keeps them prints nothing."""
    said = lambda names: ", ".join(f"`{n}`" for n in names)
    out = [T("objects.classes", file=f["file"], n=len(f["classes"]), names=said(f["classes"])) if "classes" in f else
           T("objects.subjects", file=f["file"], names=said(f["subjects"])) for f in found.get("files", [])]
    return [f"- 🗂️ {line}" for line in
            out + [T("objects.folder", folder=f["folder"], names=said(f["subjects"])) for f in found.get("folders", [])]]
