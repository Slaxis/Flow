"""The doctor, for flow.py (F166): the health of the canon across the releases. It reads the canon the ledger keeps
of each release and gives the dossier of each measure, the episodes of alert and the smallest sequence of remedies.
It keeps what the author answered to its first remedy (F167). From which urgency each level starts is given by who
calls it (F168). It knows nothing of the plan, of the modes, of the effort or of the steps of the process, and never
imports flow.py: the process asks it only what is due."""
from __future__ import annotations

import math

from sources.lang import T, name as said_as
from ledger.ledger import ledger_lines
from health.scoreboard import (CANON_MEASURES, SAME_FACT, _measure, blind_lines, blind_spots, canon_score, health, left_out, measure_name, release_canons,
                        remedy_line, small_lines, too_small, zone)

# The urgency of a measure: its solidity (1 to 5) times the distance from green it would have HORIZON releases
# ahead if it kept getting worse as in the last one. A remedy takes one release to apply and one to confirm.
HORIZON = 2
# From which urgency each level starts. Quiet is under the first.
QUIET, WARNING, DUE, URGENT = range(4)
LIMITS = (1.0, 2.0, 3.0)
# F168: when the doctor speaks is each project's choice. A word is the three urgencies the levels start at;
# `standard` is the one the count was calibrated on (decision 0022).
SCHEDULES = {"early": (0.5, 1.5, 2.5), "standard": LIMITS, "late": (1.5, 2.5, 3.5)}
MARK = ("✅", "💊", "⚠️", "🛑")
WINDOW = 12  # the releases a dossier shows
BARS = "▁▂▃▄▅▆▇█"
UNMEASURED = "·"

# The remedy of each measure (F42, the theory's "Os remédios"): four remedies for the ten measures, each a recipe in
# canon/remedies/ that /canon <remedy> reads. It only proposes items; /feature builds them.
REMEDIES = {"module_cycles": "modularize", "modules_in_cycles": "modularize", "propagation_cost": "modularize",
            "cross_package_commit_ratio": "modularize", "complexity_excess_over_10": "simplify",
            "reached_by_tests_ratio": "test", "file_excess_over_4k_tokens": "modularize",
            "dead_candidates": "prune", "closure_tokens_median": "modularize", "closure_tokens_p90": "modularize"}
SHAPED = "modularize"  # the one that starts from the recipe of the project, when there is one (F238)
SAFETY_NET = "reached_by_tests_ratio"  # red, testing what exists comes before any other remedy
# F186: the measures that a link the canon did not see can only make look worse than they are. In doubt they ask for no
# remedy; the others it can only hide, so an alert of theirs stands.
FALSE_ALARM = {"reached_by_tests_ratio", "dead_candidates"}
DOUBT = "⚪"
STEP = {"n": 1, "%": 0.01, "k": 100}  # what the last digit printed of a measure is worth, by its unit
# What was said to the first remedy, kept for the release it was asked of: the author's word, or that the code did not show what it treats.
ANSWERS = ("yes", "no", "unconfirmed")


def level_of(urgency: float, limits: tuple = LIMITS) -> int:
    return sum(urgency >= x for x in limits)


def _number(x) -> float | None:
    """A number a hand wrote in JSON, as a float: no true or false, no text, nothing without an end."""
    try:
        x = float(x) if isinstance(x, (int, float)) and not isinstance(x, bool) else math.nan
    except OverflowError:  # a whole number too long to be one
        return None
    return x if math.isfinite(x) else None


def by_hand(written, limits: tuple) -> tuple[tuple, float] | None:
    """The limits and the horizon a project wrote as numbers, `{"limits": [a, b, c], "horizon": n}`, each one
    optional: `limits` is what holds with none written. None when they cannot be read: three numbers above zero,
    each above the one before, and a horizon of zero or more. A limit of zero would leave no measure quiet."""
    if not isinstance(written, dict) or not written or set(written) - {"limits", "horizon"}:
        return None
    three, ahead = written.get("limits", list(limits)), _number(written.get("horizon", HORIZON))
    three = [_number(x) for x in three] if isinstance(three, list) and len(three) == 3 else [None]
    if None in three or ahead is None:
        return None
    return (tuple(three), abs(ahead)) if 0 < three[0] < three[1] < three[2] and ahead >= 0 else None


def said_limits(limits: tuple) -> str:
    """The three limits as people read them, each with the mark of the level it starts."""
    return " · ".join(f"{mark} {x:g}" for mark, x in zip(MARK[1:], limits))


def chart(visits: list[dict], limits: tuple = LIMITS, horizon: float = HORIZON) -> list[dict]:
    """One row per measure, with one point per release: the value, its distance from green (0 to 1), its urgency
    and its level. The urgency only goes down when the measure got better: one that only stopped getting worse is
    still where it was. The one exception is a measure warned only for rising, quiet where it stands: to stop was
    the target it was given, and when it stops the warning ends. A release that did not take the measure has no
    point, and changes nothing: `now` is the last point there is, taken at the release `at`, and `stale` says that
    it is not the last release. A measure in doubt (F186) shows its value and has no urgency, as one of a project too small for it (F257), and one that was
    not read (F249) has no value either: nothing is asked by what it was before. The next release that takes it for sure
    starts again, as the first."""
    in_doubt = [FALSE_ALARM & {m for b in blind_spots(v) for m in b["measures"] if isinstance(m, str)} | left_out(v) for v in visits]
    rows = []
    for field, _, good, unit, solid, green, red in CANON_MEASURES:
        if field in SAME_FACT:
            continue
        weight, points, now, last, at = solid.count("●"), [], None, None, None
        for i, visit in enumerate(visits):
            x = (visit.get("summary") or {}).get(field)
            z = health(x, good, green, red)
            d = None if z is None else 1 - z
            if z is None and field not in in_doubt[i]:
                points.append(None)
                continue
            if field in in_doubt[i]:
                now, last, at = {"x": x, "d": d, "urgency": 0.0, "level": QUIET, "zone": DOUBT, "doubt": True}, None, i
                points.append(now)
                continue
            rise = max(0.0, d - last["d"]) if last else 0.0
            urgency = round(weight * min(1.0, d + horizon * rise), 2)  # as it is printed: the level is read from it
            better = last is not None and d < last["d"] and _measure(x, unit) != _measure(last["x"], unit)
            stopped = not rise and level_of(round(weight * d, 2), limits) == QUIET
            if last and not better and not stopped:
                urgency = max(urgency, last["urgency"])
            last, at = {"x": x, "d": d, "urgency": urgency, "level": level_of(urgency, limits),
                        "zone": zone(x, good, green, red)}, i
            now = last
            points.append(last)
        rows.append({"field": field, "name": measure_name(field), "solid": solid, "weight": weight, "unit": unit,
                     "good": good, "green": green, "red": red, "points": points, "now": now, "at": at,
                     "stale": now is not None and at != len(visits) - 1})
    return rows


def episodes(rows: list[dict], last: int) -> list[dict]:
    """Each run of releases with a measure at time for the remedy or above, in the order they began (the highest
    level first among those of one release): where it
    started and stopped, its highest level, and how it ended: `open` (it reaches the last release), `better` (the
    release where the measure came back lower, and how many releases went by unmeasured before it), `doubt` (the
    release that took it in doubt, F186) or `unmeasured`."""
    out = []
    for r in rows:
        run = None
        for i, pt in enumerate(r["points"]):
            if pt is None:
                continue
            if pt.get("doubt"):  # nobody knows from here on: the next sure value starts again, and heals nothing
                if run:
                    out.append({**run, "end": "doubt", "at": i})
                run = None
                continue
            if pt["level"] >= DUE:
                run = run or {"field": r["field"], "name": r["name"], "unit": r["unit"], "from": i, "peak": pt["level"]}
                run.update(to=i, peak=max(run["peak"], pt["level"]), value=pt["x"])
            elif run:
                out.append({**run, "end": "better", "at": i, "after": pt["x"]})
                run = None
        if run:
            out.append({**run, "end": "open" if run["to"] == last else "unmeasured"})
    return sorted(out, key=lambda e: (e["from"], -e["peak"]))


def at_rest(row: dict, x, limits: tuple = LIMITS) -> int:
    """The level the measure would have at this value with nothing getting worse."""
    return level_of(round(row["weight"] * (1 - health(x, row["good"], row["green"], row["red"])), 2), limits)


def target(row: dict, limits: tuple = LIMITS):
    """The first value, as it is printed, at which the measure at rest is quiet: brought there, it has left the
    warning. None when it is quiet where it stands: the warning comes only from the rise, and the target is to stop
    getting worse."""
    if at_rest(row, row["now"]["x"], limits) == QUIET:
        return None
    step = STEP[row["unit"]]
    edge = row["green"] + min(1.0, limits[0] / row["weight"]) * (row["red"] - row["green"])
    n, toward_green = round(edge / step), -1 if row["good"] == "down" else 1
    while at_rest(row, n * step, limits) != QUIET:  # the edge is still inside the warning: one digit further
        n += toward_green
    return n * step


def _case(r: dict, limits: tuple) -> dict:
    """One measure of a remedy: where it stands and where the remedy should bring it. A net the limits leave quiet
    is in the treatment by its zone: its target is to leave the red."""
    own = limits if r["now"]["level"] >= WARNING else (r["weight"],)
    return {"field": r["field"], "name": r["name"], "unit": r["unit"], "value": r["now"]["x"], "level": r["now"]["level"],
            "target": target(r, own), "at": r["at"] if r["stale"] else None}


def treatment(rows: list[dict], limits: tuple = LIMITS) -> list[dict]:
    """The smallest sequence of remedies: the measures in alert now, grouped by the remedy that treats them, the
    most urgent first. With the reach of the tests red, testing what exists comes before any other (the net before
    the surgery): by its zone, whatever level the limits of the project give it (F168), and as due as the surgery it
    comes before. Alone it asks nothing: there is no surgery. A measure the last release did not take is in alert by
    its last value: nobody saw it get better."""
    sick = sorted((r for r in rows if r["now"] and r["now"]["level"] >= WARNING),
                  key=lambda r: -r["now"]["urgency"])  # in a tie, the order of the table: the first principle first
    net = [r for r in rows if r["field"] == SAFETY_NET and r["now"] and r["now"]["zone"] == "🔴"] if sick else []
    treated = list({r["field"]: r for r in net + sick}.values())
    out = []
    for key in dict.fromkeys(REMEDIES[r["field"]] for r in treated):
        treats = [r for r in treated if REMEDIES[r["field"]] == key]
        out.append({"remedy": key, "command": f"/canon {said_as('remedies', key)}",
                    "level": max(r["now"]["level"] for r in treats), "measures": [_case(r, limits) for r in treats]})
    if net:
        out[0]["level"] = max(step["level"] for step in out)
    return out


def exam(p, limits: tuple = LIMITS, horizon: float = HORIZON) -> dict | None:
    """What the doctor finds in the ledger of a project, read with the limits and the horizon given; None when no
    release had its canon measured."""
    visits = release_canons(p)
    if not visits:
        return None
    rows = chart(visits, limits, horizon)
    worst = [max((lv for lv in at_release if lv is not None), default=QUIET)
             for at_release in zip(*(_held(r["points"]) for r in rows))]
    since = next((n for n, lv in enumerate(reversed(worst)) if lv < DUE), len(worst))
    steps = treatment(rows, limits)
    return {"level": worst[-1], "since": since, "releases": len(visits), "release": visits[-1].get("release"),
            "limits": list(limits), "horizon": horizon,
            "versions": [v.get("version") for v in visits], "scores": [canon_score(v.get("summary")) for v in visits],
            "blind": blind_lines(visits[-1]) + small_lines(visits[-1]), "small": sorted(too_small(visits[-1].get("summary"))), "rows": rows, "episodes": episodes(rows, len(visits) - 1), "treatment": steps,
            "answer": said(p, visits[-1].get("release"), steps, worst[-1])}


def said(p, release, steps: list[dict], level: int = DUE) -> dict | None:
    """The author's last word to the first remedy of this release: None when nothing was said of it, as when the
    release was measured again and its first remedy is another. A release is its name, as in `release_canons`: measured
    again at another version, after the corrections of its test, it is still the one that was asked. A no given at a
    warning, when nothing was asking, is no answer to the remedy that came due after it (F168): the doctor asks."""
    first = steps[0]["remedy"] if steps else None
    last = next((l for l in reversed(ledger_lines(p)) if l.get("kind") == "remedy" and l.get("release") == release
                 and l.get("remedy") == first and l.get("answer") in ANSWERS), None)
    return None if last and level >= DUE and _unasked(last) else last


def _unasked(line: dict) -> bool:
    """A no kept under time for the remedy: nothing was asking when it was said."""
    was = line.get("level")
    return line["answer"] == "no" and isinstance(was, int) and was < DUE


def answer(p, found: dict, word: str) -> dict:
    """Keeps the author's word to the first remedy of the treatment, for the last release measured."""
    return remedy_line(p, found["release"], found["versions"][-1], found["level"], found["treatment"][0]["remedy"], word)


def due(found: dict | None) -> dict | None:
    """What the process needs when a remedy is due (F167): the level, for how many releases, the first remedy, whether
    its alert rests only on values the last release did not take (`stale`), and the author's answer for this release.
    None under time for the remedy."""
    if not found or found["level"] < DUE or not found["treatment"]:
        return None
    first, last = found["treatment"][0], found["answer"] or {}
    # the alert is of the measures at time for the remedy or above: one at a warning asks nothing, old or not. With
    # none there, the net was put first and is due by the surgery behind it: the alert is of that surgery (F168)
    alert = _alert_of(first) or [m for step in found["treatment"] for m in _alert_of(step)]
    return {"level": found["level"], "since": found["since"], "version": found["versions"][-1],
            "remedy": first["remedy"], "command": first["command"],
            "stale": all(m["at"] is not None for m in alert),
            "answer": last.get("answer"), "on": str(last.get("at") or "")[:10]}


def _alert_of(step: dict) -> list[dict]:
    return [m for m in step["measures"] if m["level"] >= DUE]


def _held(points: list) -> list:
    """The level of a measure at each release: where it was not taken, the one of the last time it was."""
    out, level = [], None
    for pt in points:
        level = pt["level"] if pt else level
        out.append(level)
    return out


def level(p, limits: tuple = LIMITS, horizon: float = HORIZON) -> int:
    """All the process needs to know: 0 quiet, 1 a warning, 2 time for the remedy, 3 urgent."""
    found = exam(p, limits, horizon)
    return found["level"] if found else QUIET


def spark(distances: list) -> str:
    return "".join(UNMEASURED if d is None else BARS[round(min(1.0, max(0.0, d)) * (len(BARS) - 1))] for d in distances)


def _end(e: dict, versions: list) -> str:
    if e["end"] == "better":
        gap = e["at"] - e["to"] - 1
        return T("doctor.better", v=versions[e["at"]], a=_measure(e["value"], e["unit"]), b=_measure(e["after"], e["unit"])) \
            + (T("doctor.gap", n=gap) if gap else "")
    return T("doctor.in_doubt", v=versions[e["at"]]) if e["end"] == "doubt" else T(f"doctor.{e['end']}")


def _as_of(versions: list, at) -> str:
    """Beside a value that is not of the last release: which release it is of."""
    return "" if at is None else T("doctor.as_of", v=versions[at])


def _dossier(found: dict, start: int) -> list[str]:
    """One line per measure that was in alert in the releases shown, or is now; the others are named under it."""
    versions = found["versions"]
    seen = [r for r in found["rows"] if any(pt and pt["level"] for pt in r["points"][start:]) or r["now"] and (r["now"]["level"] or r["now"].get("doubt"))]
    out = [T("doctor.dossier"), "", T("doctor.columns"), "|---|:-:|---|:-:|:-:|:-:|"]
    for r in sorted(seen, key=lambda r: -r["now"]["urgency"]):
        now = r["now"]
        today = f"{_measure(now['x'], r['unit'])} {now['zone']}" + _as_of(versions, r["at"] if r["stale"] else None)
        bars = spark([None if pt is None or pt.get("doubt") else pt["d"] for pt in r["points"][start:]])
        felt = f"— | {DOUBT}" if now.get("doubt") else f"{now['urgency']:.2f} | {MARK[now['level']]}"
        out.append(f"| {r['name']} | {r['solid']} | `{bars}` | {today} | {felt} |")
    scores = found["scores"][start:]
    last = "—" if scores[-1] is None else f"{scores[-1]:.0%}"
    out.append(f"| **{T('doctor.score')}** | | `{spark([None if q is None else 1 - q for q in scores])}` | {last} | | |")
    quiet = [r["name"] for r in found["rows"] if r not in seen and any(r["points"][start:])]
    return out + ["", T("doctor.legend", a=versions[start], b=versions[-1])
                  + (T("doctor.never", names=", ".join(quiet)) if quiet else "")]


def _episodes(found: dict, start: int) -> list[str]:
    versions = found["versions"]
    shown = [e for e in found["episodes"] if e.get("at", e["to"]) >= start]
    lines = [f"- {MARK[e['peak']]} {e['name']} · "
             + T("doctor.span", a=versions[e["from"]], b=versions[e["to"]], n=e["to"] - e["from"] + 1)
             + f" · {_end(e, versions)}" for e in shown]
    return [T("doctor.episodes"), "", *(lines or [T("doctor.no_episode")])]


def shape_line(recipe: str | None, known: list[str]) -> str | None:
    """Where the remedy of the tangled parts leads (F238): the recipe of this kind of project. None when the project said that none fits, or Flow has none."""
    if recipe in known:
        return T("doctor.recipe", kind=T(f"recipe.{recipe}"), name=recipe)
    if recipe == "none" or not known:
        return None
    kinds = ", ".join(T(f"recipe.{r}") for r in known)
    return T("doctor.recipe_unknown", name=recipe, kinds=kinds) if recipe else T("doctor.recipe_unsaid", kinds=kinds)


def _treatment(found: dict, shape: str | None = None) -> list[str]:
    steps, versions = found["treatment"], found["versions"]
    if not steps:
        return [T("doctor.treatment"), "", T("doctor.no_treatment")]
    out = [T("doctor.treatment"), "", T("doctor.treat_columns"), "|:-:|---|---|---|---|"]
    for i, step in enumerate(steps, 1):
        goals = "; ".join(f"{_measure(m['value'], m['unit'])}{_as_of(versions, m['at'])} → "
                          + (T("doctor.stop_rising") if m["target"] is None else _measure(m["target"], m["unit"]))
                          for m in step["measures"])
        when = f"{MARK[step['level']]} " + T("doctor.now" if step["level"] >= DUE else "doctor.optional")
        out.append(f"| {i} | `{step['command']}` | {', '.join(m['name'] for m in step['measures'])} | {goals} | {when} |")
    out += ["", shape] if shape and any(step["remedy"] == SHAPED for step in steps) else []
    now = sum(step["level"] >= DUE for step in steps)
    out += ["", T("doctor.total", n=len(steps)) + T("doctor.total_now", n=now) + T("doctor.total_note")]
    last = found["answer"]
    if last:
        out += ["", T(f"doctor.said.{last['answer']}", on=str(last.get("at") or "")[:10])]
    elif found["level"] >= DUE:
        out += ["", T("doctor.ask", command=steps[0]["command"])]
    return out


def screen(title: str, found: dict | None, shape: str | None = None) -> list[str]:
    """The doctor's screen: the verdict, the dossier (one line per measure in alert in the last releases, its distance
    from green across them), the episodes and the treatment, with the `shape` its remedy of the parts leads to."""
    if found is None:
        return [T("canon.none")]
    start = max(0, found["releases"] - WINDOW)
    half = found["level"] == QUIET and any(r["now"] and r["now"]["x"] is None for r in found["rows"])  # nobody saw the rest (F249)
    head = (f"{DOUBT} **{T('doctor.level.unread')}** · " if half else f"{MARK[found['level']]} **{T('doctor.level.' + str(found['level']))}** · ") \
        + T("doctor.measured", n=found["releases"])
    if found["since"]:
        head += " · " + T("doctor.in_alert", n=found["since"])
    # what the project chose is said, so each level is read by it
    own = [T("doctor.limits", limits=said_limits(found["limits"]), standard=said_limits(LIMITS))] * (tuple(found["limits"]) != LIMITS) \
        + [T("doctor.horizon", n=found["horizon"], standard=HORIZON)] * (found["horizon"] != HORIZON)
    own = [" ".join(own), ""] if own else []
    if found["blind"]:
        doubted = [r for r in found["rows"] if r["now"] and r["now"].get("doubt") and r["field"] not in found["small"]]
        seen, unread = (", ".join(r["name"] for r in doubted if (r["now"]["x"] is None) == none) for none in (False, True))
        own += [*found["blind"], *([T("doctor.doubt", names=seen)] if seen else []), *([T("doctor.unread", names=unread)] if unread else []), ""]
    return [T("doctor.title", title=title, v=found["versions"][-1]), "", head, "", *own,
            *_dossier(found, start), "", *_episodes(found, start), "", *_treatment(found, shape)]
