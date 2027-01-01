"""The map of the releases (F271): one line for each open one, in the order they will be built, with its state, what whoever uses the
project will notice, and how much is built. What no release holds is a number under it."""
from __future__ import annotations

import re

from pack.cut import open_of
from pack.round import settled
from pack.run import current
from project.page import Page
from project.plan import read_road
from project.project import DEFAULTS
from project.releases import called, next_id, open_rows, twice
from release.proof import approved
from sources.lang import T

WIDE = 100  # letters of what one notices
BUILDING = ("next", "started", "later")
# what the row says before it: where the release came from, its dates, the version it was thought for, and the words of who asked
ORIGIN = re.compile(r"(planned|harvested|\d{4}-\d\d-\d\d)(\s*,.*)?|v?\d+(\.\d+)+")
ASKED = re.compile(r'\[[DP]\][^":]*(?:"[^"]*"[^":]*)*:\s+')
VERSION = re.compile(r"\(v?\d+(?:\.\d+)+\)\s*|v?\d+(?:\.\d+)+:\s+")


def lines(now) -> list[dict]:
    """The open releases, each with its state: `next`, `started`, `later`, `empty`, `yours`, `review`, `test` or `close`."""
    out = [_line(now, r) for r in open_rows(now)]
    building = current(now) or {}
    coming = next((n for n, r in enumerate(out) if r["state"] in BUILDING and all(r[k] == building.get(k) for k in ("name", "packs"))), None)
    return [{**r, "state": "next"} if n == coming else r for n, r in enumerate(out)]


def _line(now, release: dict) -> dict:
    ids = list(dict.fromkeys(f for k in release["packs"] for f in now["all_packs"][k]["features"] if f in now["state"]))
    mine, unbuilt = now.planned(ids), list(dict.fromkeys(i for k in release["packs"] for i in open_of(now, k)))
    left = [i for i in unbuilt if i in now["state"]]  # an id the backlog does not have is no feature
    lacks = not release["packs"] or bool(release["lost"]) or any(not now["all_packs"][k]["features"] for k in release["packs"])
    begun = len(left) < len(mine) or any(now["state"].get(i) == "doing" for i in left)
    return {**release, "state": ("started" if begun else "later") if left else "empty" if lacks else _built(now, mine),
            "begun": bool(left) and begun, "built": len([i for i in mine if i not in left]), "all": len(mine)}


def _built(now, mine: list[str]) -> str:
    """Where a release with nothing left to build stands."""
    states = {now["state"][i] for i in mine}
    if not mine:
        return "yours"
    if states & {"built", "review"}:  # with no PR to carry it, what is built is still underway
        return "review" if now.project.ship == "pr" or "review" in states else "started"
    waits = "dev" in states if now.project.integration else any(i not in now["closed_in"] for i in mine)
    return "test" if waits and not approved(now) else "close"


def loose(now) -> list[str]:
    """What is still to build and in no open release."""
    held = {f for r in open_rows(now) for k in r["packs"] for f in now["all_packs"][k]["features"]}
    return now.planned([i for i, s in now["state"].items() if s in ("todo", "doing") and i not in held])


def notices(sees: str) -> str:
    """What one will notice, from the words of the row, without where they came from, and short enough for a line."""
    parts = re.split(r"\s+·(?:\s+|$)", sees)
    while parts and ORIGIN.fullmatch(parts[0].strip()):
        parts = parts[1:]
    said = " · ".join(parts).strip()
    said = VERSION.sub("", ASKED.sub("", said, count=1), count=1) if ASKED.match(said) or VERSION.match(said) else said
    if len(said) <= WIDE:
        return said
    said = said[:WIDE].rsplit(" ", 1)[0]
    if said.count("`") % 2:  # a code cut in the middle would take the rest of the table with it
        said = said[:said.rindex("`")]
    return said.rstrip("\\ ,;:.(") + "…"


def view(now) -> list[str]:
    now = settled(now)  # an idea let go by the approval holds no release
    rows, free = lines(now), loose(now)
    begun, bare, same = sum(r["begun"] for r in rows), sum(not r["id"] for r in rows), twice(now)
    title = T("releases.title", project=now.project.title, n=len(rows))
    table = ["", T("releases.columns"), "|---|---|---|---|:-:|", *map(_row, rows)] if rows else ["", T("releases.none")]
    under = [T("releases.together", n=begun)] * (begun > 1) + [T("releases.loose", n=len(free))] * bool(free) \
        + [T("releases.twice", ids=", ".join(same))] * bool(same) + [T("releases.no_id", n=bare)] * bool(bare)
    return [title, *table, *([""] if under else []), *(f"- {line}" for line in under)]


def _row(r: dict) -> str:
    name = f"**{r['name']}**" if r["state"] == "next" else r["name"]
    return f"| {T('releases.' + r['state'])} | {r['id'] or '—'} | {name} | {notices(r['sees'])} | {r['built']}/{r['all']} |"


def number(p, now) -> list[dict]:
    """Writes an id in each open release that has none, in the order of the map, and nothing else of the roadmap; the ones it numbered."""
    path = p.root / p.cfg.get("roadmap", DEFAULTS["roadmap"])
    with path.open(encoding="utf-8", newline="") as f:
        page = Page(f.read())
    was = read_road(p, page.text())
    releases, rows, done = lambda h: h[:2] == ["Release", "Packs"], [dict(r) for r in now.rows], []
    names = [r["name"] for r in open_rows(now)]
    bare = [r["name"] for r in open_rows(now) if not r["id"]]
    if same := sorted({n for n in bare if names.count(n) > 1}):
        raise ValueError(T("releases.namesakes", names=", ".join(same)))
    if cut := [r["Release"] for r in page.too_wide(releases) if r["Release"] in bare]:
        raise ValueError(T("releases.bar", names=", ".join(cut)))
    if other := [r["Id"] for r in page.rows(releases) if r["Release"] in bare and r.get("Id", "").strip("`* —-")]:
        raise ValueError(T("releases.other_id", ids=", ".join(other)))  # the author's own mark: it is not ours to replace
    if bare:
        page.widen(releases, "Id")
    for name in bare:
        row = next(r for r in rows if r["name"] == name and not r["id"])
        row["id"] = next_id(rows)
        page.set(releases, lambda r, name=name: r["Release"] == name, "Id", row["id"])
        done.append(row)
    text = page.text()
    given = {r["name"]: r["id"] for r in done}
    now_reads = read_road(p, text)
    seen = {r["name"]: r["sees"] for r in now_reads["releases"]}  # a row with no last bar did not show its last cell, and now does
    right = {**was, "releases": [{**r, "id": given.get(r["name"], r["id"]), "sees": r["sees"] or seen.get(r["name"], "")} for r in was["releases"]]}
    if now_reads != right or len(given) != len(bare):
        raise ValueError(T("releases.unreadable"))
    if done:
        with path.open("w", encoding="utf-8", newline="") as f:
            f.write(text)
    return done


def numbered(done: list[dict]) -> str:
    return T("releases.numbered", names=", ".join(map(called, done))) if done else T("releases.all_numbered")
