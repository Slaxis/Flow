"""The block of a turn (F142): what `flow.py --ledger` prints when a batch closes, and the report opens with. One turn of
the machine takes the project from one version to the next, C_t to C_{t+1} in the theory. Always the same seven rows, in
the order of the turn: a row with nothing to say says so and stays. A light only where the number has something to be read
against. It reads lines of the ledger and writes nothing."""
from __future__ import annotations

import re

from energy import per_feature, short
from scoreboard import CANON_EPS, CANON_MEASURES, _measure, canon_score, face, measured, score, tally

# The energy of a feature against the usual of the project: up to CLOSE times it 🟢, up to FAR times 🟡, above it 🔴. With
# fewer than ENOUGH features measured there is no usual yet.
CLOSE, FAR, ENOUGH = 1.25, 2, 3
NAME = 60  # what fits of the name of a feature


def _plain(text: str, most: int | None = None) -> str:
    """A text inside a cell: one line, with no bar of the table."""
    text = " ".join(str(text).replace("|", "/").split())
    return text if most is None or len(text) <= most else text[:most - 1].rstrip() + "…"


def _asked(ids: list[str], names: dict) -> str:
    if len(ids) == 1 and names.get(ids[0]):
        return f"**{ids[0]}** {_plain(names[ids[0]], NAME)}"
    return ", ".join(f"**{i}**" for i in ids) or "sem id"


def _changed(line: dict) -> str:
    n = line["files"]
    return f"+{line['insertions']} −{line['deletions']} · {n} arquivo{'s' if n != 1 else ''}" if n else "nenhum arquivo"


def _energy(line: dict, before: list[dict]) -> tuple[str, str]:
    c = line.get("cost")
    if not c:
        return "não medida: não achei as sessões do agente", "⚪"
    n = max(1, len(set(line["ids"])))
    each = c["energy"] / n
    said = f"{short(c['energy'])}{f' · {short(each)} por feature' if n > 1 else ''} · {c['active_minutes']} min"
    alike = per_feature(before, line.get("mode"), line.get("effort"))
    usual = alike if alike and alike[1] >= ENOUGH else per_feature(before)
    if not usual or usual[1] < ENOUGH or not usual[0]:
        return said, "⚪ ainda sem média"
    times = each / usual[0]
    light = "🟢" if times <= CLOSE else "🟡" if times <= FAR else "🔴"
    off = round(100 * (times - 1))
    return said, f"{light} {f'{off:+d}% da média' if off else 'na média'}".replace("-", "−")


def _review(found: dict | None) -> tuple[str, str]:
    if found is None:
        return "não rodou", "⚪"
    fixed, planned = found.get("bugs", 0), found.get("old", 0) + found.get("known", 0)
    n = fixed + planned
    if not n:
        return "nenhum bug", "🟢"
    parts = [f"{n} bug{'s' if n != 1 else ''}"]
    if fixed:
        parts.append(f"🔧 {fixed} corrigido{'s' if fixed != 1 else ''}")
    if planned:
        parts.append(f"📋 {planned} no plano")
    return " · ".join(parts), "🟡" if planned else "🟢"


def _tests(text: str | None) -> tuple[str, str]:
    m = re.fullmatch(r"(\d+)/(\d+)/(\d+)", (text or "").strip())
    if not m or not int(m[1]) + int(m[2]):
        return "não informados" if not m else "nenhum rodou", "⚪"
    passed, failed, skipped = map(int, m.groups())
    said = f"{passed} passaram · {failed} falharam" + (f" · {skipped} pulados" if skipped else "")
    return said, "🔴" if failed else "🟢"


def _canon(line: dict, before: list[dict], why: str | None) -> tuple[str, str]:
    """The score against the turn before, or the release measured since, and what got worse."""
    now = line.get("canon")
    if not now:
        return f"não medido: {_plain(why or 'sem canon', 80)}", "⚪"
    was = next((c for l in reversed(before) if (c := l.get("canon") if l.get("kind") == "feature" else
                                                l.get("summary") if l.get("kind") == "canon" else None)), None)
    both = measured(now, was)
    a, b = canon_score(was, both), canon_score(now, both)
    if a is None or b is None:
        q = canon_score(now)
        return ("—" if q is None else f"{q:.0%}"), "⚪ primeira medida"
    worse = [f"{name} {_measure(was[k], unit)} → {_measure(now[k], unit)}" for k, name, _, good, unit, *_ in CANON_MEASURES
             if k in both and _measure(was[k], unit) != _measure(now[k], unit) and (now[k] > was[k]) == (good == "down")]
    light = "🔴" if a - b >= CANON_EPS else "🟡" if worse else "🟢"
    more = f" (+{len(worse) - 1})" if len(worse) > 1 else ""
    how = f"▲ pior: {worse[0]}{more}" if worse else "▼ melhor" if b - a >= CANON_EPS else "="
    return f"{a:.0%} → {b:.0%}", f"{light} {how}"


def _pleased(before: list[dict]) -> str:
    last = next((s for l in reversed(before) if l.get("kind") == "notes" and (s := score(tally(l))) is not None), None)
    return "⚪ primeiro teste" if last is None else f"{face(last)} {last:.2f} no último"


def turn_block(line: dict, before: list[dict], names: dict, why: str | None = None) -> list[str]:
    """`before`: the ledger as it was when this line was written; `names`: what each id is called in the checklist;
    `why`: what the canon answered when it could not measure."""
    now = line["version"]
    was = next((l["version"] for l in reversed(before) if l.get("kind") in ("feature", "release") and l.get("version")), now)
    rows = [("📥", "Pedido", _asked(line["ids"], names), ""), ("🔨", "Mudança", _changed(line), ""),
            ("⚡", "Energia", *_energy(line, before)), ("🥊", "Revisão", *_review(line.get("hostile"))),
            ("✅", "Testes", *_tests(line.get("tests"))), ("🔬", "Projeto", *_canon(line, before, why)),
            ("🧪", "Satisfação", "🫵 sua vez", _pleased(before))]
    return [f"### 🌊 {f'v{was} → ' if was != now else ''}v{now}", "", "| | | Nesta volta | Sinal |", "|:-:|---|---|---|",
            *(f"| {' | '.join(r)} |" for r in rows)]
