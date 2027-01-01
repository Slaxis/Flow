"""The cut of a release, written in the plan with the author's yes (F231): each pack a row of the roadmap, with an id nobody else
has, its story, and the row of the release. From then on the packs stay as they are until the release closes. It writes the roadmap
and nothing else of the plan, and nothing at all when what it would write does not read back as proposed."""
from __future__ import annotations

import datetime as dt

from project.page import Page
from project.plan import PACK, STORY, Plan, is_closed, is_open, read_road
from project.project import DEFAULTS
from project.releases import LETTER, WORDS, by_name, folded, next_id, of_pack, taken
from project.tables import column
from project.track import BUILT
from sources.lang import T, name as said_as, names


def numbered(now: Plan, blocks: list[dict], release: str = "") -> list[dict]:
    """Each block by the id it will have in the plan. The one that is already a pack of the roadmap, with the same features left, is
    that pack: it keeps its id and its name, unless two rows write that id or it is of another `release`. The others take the next free numbers."""
    used = [int(k[1:]) for k in [*now["all_packs"], *(k for r in now.rows for k in r["packs"] if PACK.match(k))]]
    free, out = max(used, default=0) + 1, []
    left = {frozenset(open_of(now, k)): k for k in now["all_packs"] if of_pack(now, k) <= {release} and k not in now.twice}
    for b in blocks:
        mine = left.get(frozenset(b["ids"]))
        out.append({**b, "id": mine or f"P{free}", "kept": bool(mine), **({"name": now["all_packs"][mine]["name"]} if mine else {})})
        free += not mine
    return out


def open_of(now: Plan, pack: str) -> list[str]:
    """The features of a pack still to build, in the order of its row; the hand test is no work."""
    return now.planned([f for f in now["all_packs"][pack]["features"] if now["state"].get(f, "todo") not in BUILT])


def release_name(now: Plan, name: str) -> str:
    """The name of the release a cut is for: refused when it reads as a closed one or as a word of the command, or when that release took its packs already."""
    name = _cell(name)
    if not name or not is_open(name) or folded(name) in WORDS or LETTER.fullmatch(name):
        raise ValueError(T("cut.bad_release", name=name or "—"))
    mine = by_name(now.rows, name)
    if mine and any(k in now["all_packs"] for k in mine["packs"]):
        raise ValueError(T("cut.taken", name=mine["name"]))
    return mine["name"] if mine else name


def accept(p, now: Plan, cut: dict) -> str:
    """Writes the proposal in the roadmap; the name of its release."""
    name, blocks = release_name(now, cut["release"]), cut["blocks"]
    ids = [i for b in blocks for i in b["ids"]]
    if gone := [i for i in ids if i not in now["state"]]:
        raise ValueError(f"{T('cut.gone', ids=', '.join(gone))}. {T('pack.again')}")
    if held := [i for i in ids if i in taken(now)]:
        raise ValueError(f"{T('cut.elsewhere', ids=', '.join(held))}. {T('pack.again')}")
    if clash := [b["id"] for b in blocks if (b["id"] in now["all_packs"]) != b["kept"] or b["id"] in now.twice or b["kept"] and not of_pack(now, b["id"]) <= {name}]:
        raise ValueError(f"{T('cut.clash', ids=', '.join(clash))}. {T('pack.again')}")
    path = p.root / p.cfg.get("roadmap", DEFAULTS["roadmap"])
    with path.open(encoding="utf-8", newline="") as f:
        page = Page(f.read())
    _write(page, now, name, _cell(cut.get("sees", "")), blocks)
    text = page.text()
    _check(p, now, name, blocks, text)
    with path.open("w", encoding="utf-8", newline="") as f:
        f.write(text)
    return name


def _check(p, now: Plan, name: str, blocks: list[dict], text: str) -> None:
    road = read_road(p, text)
    """What was written reads back as it was proposed: the packs, each with its release and its story, and one row for the release."""
    rows = [r for r in road["releases"] if r["name"] == name]
    said = lambda b: {key: _cell(b.get(key, "")) for key in STORY}
    held = [f for v in road["packs"].values() for f in v["features"]]
    before = [f for v in now["all_packs"].values() for f in v["features"]]
    right = [r["packs"] for r in rows] == [[b["id"] for b in blocks]] and list(road["items"].items()) == list(now["titles"].items()) \
        and all(road["stories"].get(b["id"]) == said(b) for b in blocks) \
        and all((k := road["packs"].get(b["id"])) and set(b["ids"]) <= set(k["features"]) and k["release"] in ("", name) for b in blocks) \
        and all(held.count(i) == 1 for b in blocks for i in b["ids"]) and set(before) <= set(held)
    if not right:
        raise ValueError(T("cut.unreadable"))


def _cell(text) -> str:
    """A text that fits in a cell of a table."""
    return " ".join(str(text).replace("|", "/").split())


def _write(page: Page, now: Plan, name: str, sees: str, blocks: list[dict]) -> None:
    new = [b for b in blocks if not b["kept"]]
    came, gone = _take_out(page, now, {i: b["id"] for b in new for i in b["ids"]})
    packs = page.table(lambda h: h[:2] == ["Id", "Pack"] and "Features" in h, "Packs", ["Id", "Pack", "Features", "Release"])
    for b in blocks:
        if b["kept"]:
            page.set(packs, lambda r, k=b["id"]: r["Id"] == k, "Release", name)
        else:
            origin = f" ({T('cut.from', packs='; '.join(came[b['id']]))})" if came.get(b["id"]) else ""
            page.add(packs, {"Id": b["id"], "Pack": _cell(b["name"]) + origin, "Features": ", ".join(b["ids"]), "Release": name})
    heads = ["Pack", *(said_as("headers", h) for h in STORY.values())]
    told = page.table(lambda h: h[:1] == ["Pack"] and column(h, *names("headers", "end")) is not None, T("cut.stories"), heads, after=packs)
    at = {key: page.head(told)[n] for key, h in STORY.items() if (n := column(page.head(told), *names("headers", h))) is not None}
    page.drop(told, lambda r: r["Pack"] in gone | {b["id"] for b in blocks})
    for b in blocks:
        page.add(told, {"Pack": b["id"], **{at[key]: _cell(b.get(key, "")) for key in at}})
    _release(page, name, sees, [b["id"] for b in blocks], gone, next_id(now.rows))


def _take_out(page: Page, now: Plan, moved: dict[str, str]) -> tuple[dict[str, list[str]], set[str]]:
    """Takes the features that change pack out of the rows they were in. A row left with none goes away, and what it was called
    stays in the name of the pack that took its features: the words may be the author's. A pack of a closed release is what that
    version was: its row stays, even with none, and so does the row of the release."""
    packs = lambda h: h[:2] == ["Id", "Pack"] and "Features" in h
    came, gone = {}, set()
    closed = {k for r in now.rows if is_closed(r["name"]) for k in r["packs"]}
    for row in page.rows(packs):  # each row by itself: two may have one id
        k, features = row["Id"], [f.strip() for f in row["Features"].split(",") if f.strip()]
        out = [f for f in features if f in moved]
        if not out:
            continue
        rest = [f for f in features if f not in moved]
        stays = bool(rest) or k in closed or is_closed(row.get("Release", ""))
        if stays:
            page.set(packs, lambda r, was=row: r == was, "Features", ", ".join(rest))
        else:
            page.drop(packs, lambda r, was=row: r == was)
            gone.add(k)
        for to in dict.fromkeys(moved[f] for f in out):
            came.setdefault(to, []).append(k if stays else f"{k} {row['Pack']}")
    gone -= {row["Id"] for row in page.rows(packs)}
    return came, gone


def _release(page: Page, name: str, sees: str, ids: list[str], gone: set[str], new: str) -> None:
    """Its row in the table of the releases; a `new` one takes the next id, in a table that has ids."""
    match = page.table(lambda h: h[:2] == ["Release", "Packs"], "Releases", ["Release", "Packs", said_as("headers", "sees")])
    head = page.head(match)
    for row in page.rows(match):
        if gone & set(left := [k.strip().upper() for k in row["Packs"].split(",")]):
            page.set(match, lambda r, was=row: r["Packs"] == was["Packs"], "Packs", ", ".join(k for k in left if k not in gone))
    mine = lambda r: r["Release"] == name
    if any(map(mine, page.rows(match))):
        return page.set(match, mine, "Packs", ", ".join(ids))
    said = f"planned · {dt.date.today().isoformat()} · {sees}"
    page.add(match, {"Release": name, "Packs": ", ".join(ids), **({head[2]: said} if len(head) > 2 and head[2] != "Id" else {}), "Id": new},
             after=lambda r: r["Release"] and is_open(r["Release"]))
