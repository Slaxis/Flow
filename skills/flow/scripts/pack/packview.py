"""The screen of `/pack`: each block by a name and a story (F218), the graph of who waits for whom and the pipelines, the
ways to run them all (F219, F228), for the author to decide by, with one suggestion, at the end (F222). Each has the id it will have in the plan (F223, F231). The cut comes from `blocks.py`;
the name and the story are written by the skill, which read the code, and come here with the block they are of."""
from __future__ import annotations

import re

from pack.blocks import arrows, each_once, share, strategies
from ledger.energy import short
from sources.lang import T

WIDE = 100    # characters of a line of the graph
NAME = 40     # characters of a name: two of them and an arrow fit in a line
STUCK = 6     # what waits, shown one by one
STORY = ("icon", "name", "what", "first", "end", "test")


def blank(blocks: list[dict], found: list[dict], said: dict) -> list[dict]:
    """The blocks as the cut left them, with the story still to write: what the skill fills and sends back."""
    named = {c["id"]: c for c in found}
    return [{"ids": b["ids"], "after": b["after"], "why": _why(b, blocks, named, said), **dict.fromkeys(STORY, ""),
             **({"name": short_name(b["name"])} if b["kept"] else {})} for b in blocks]


def _why(b: dict, blocks: list[dict], found: dict, said: dict) -> str:
    tied = T("pack.tied", which=", ".join(blocks[n - 1]["id"] for n in b["after"])) if b["after"] else T("pack.alone")
    return inside(b, found, said) or tied


def inside(b: dict, found: dict, said: dict) -> str:
    """What ties the block: the files two of its features name, and who waits for whom. A block of one has nothing to tie."""
    seen = each_once([f for i in b["ids"] for j in b["ids"] if i != j for f in share(said[i]["files"], said[j]["files"])])
    waits = [T("pack.depends", id=i, on=", ".join(on)) for i in b["ids"] if (on := [d for d in found[i]["waits"] if d in b["ids"]])]
    same = [T("pack.same", files=", ".join(seen[:3]) + ("…" if len(seen) > 3 else ""))] if seen else []
    return " · ".join(same + waits)


def told(blocks: list[dict], stories) -> list[dict]:
    """Each block with its story. One with none, or half of one, is refused: the screen is for deciding."""
    well = isinstance(stories, list) and all(isinstance(s, dict) and isinstance(s.get("ids"), list) for s in stories)
    if not well:
        raise ValueError(T("pack.no_story"))
    by = {tuple(map(str, s["ids"])): {k: _line(s.get(k)) for k in STORY} for s in stories}
    out = [{**b, **by.get(tuple(b["ids"]), {}), **({"name": short_name(b["name"])} if b["kept"] else {})} for b in blocks]
    bare = ["[" + ", ".join(b["ids"]) + "]" for b in out if not all(b.get(k) for k in STORY)]
    if bare:
        raise ValueError(T("pack.unnamed", blocks=", ".join(bare), fields=", ".join(STORY)))
    names = [b["name"] for b in out]
    wrong = [b["name"] for b in out if not b["kept"] and (len(b["name"]) > NAME or names.count(b["name"]) > 1)]  # a kept one is named by the plan
    if wrong:
        raise ValueError(T("pack.bad_name", names=", ".join(dict.fromkeys(wrong)), most=NAME))
    return out


def _line(text) -> str:
    return " ".join(text.split()) if isinstance(text, str) else ""


def pipelines(blocks: list[dict], form: str | None, rest: dict) -> dict[str, list[list[dict]]]:
    """The ways to run every pack, each a list of steps (F228). The first is the marked one: the form typed, the one the skill
    recommends, or the one of the script."""
    ways = strategies(blocks, bool(rest["one_writer"]))
    return _marked(ways, (form if form in ways else "delegate") if form else rest["recommend"])


def lettered(ways: dict) -> dict[str, list[list[dict]]]:
    """Each pipeline by the id the author types: A, the marked one, then B and C."""
    return dict(zip("ABC", ways.values()))


def view(title: str, blocks: list[dict], found: list[dict], held: dict, mean: float | None, form: str | None, rest: dict, ways: dict) -> list[str]:
    """Every pack is shown, since the yes writes them all; with a `form` typed, only its pipeline. The end is the only place that says
    what to type (F222): the yes, and what runs after it, the first step of the pipeline marked in the table."""
    if not blocks:
        return [T("pack.title", title=title), "", T("pack.nothing"), *waiting_rows(held, found)]
    one_writer = bool(rest["one_writer"])
    way, steps = next(iter(ways.items()))
    if form:  # the author chose it: no reason for another
        because, table = "", _compare({way: steps}, one_writer, len(blocks))[:-2] if form == way else _why_not(one_writer)
    else:
        because, table = _line(rest["because"]), _compare(ways, one_writer, len(blocks))
    if any(len(s) > 1 for s in ([steps] if form else ways.values())):
        table = [*table, "", T("pack.one_step")]
    return [T("pack.title", title=title), "", T("cut.for", name=rest["release"]), "", "```", *graph(blocks), "```",
            *(line for b in blocks for line in _story(b, blocks, mean)), *waiting_rows(held, found), *table,
            "", T("pack.forecast"), "", f"👉 `/pack yes` {T('cut.yes', call=call(steps[0]))}" + (f" · {because}" if because else "")]


def _marked(ways: dict, way: str | None) -> dict:
    """The pipeline the skill recommends takes the first place, and the mark; with none said, the one of the script."""
    if way and way not in ways:
        raise ValueError(T("pack.no_way", way=way, ways=", ".join(ways)))
    return {way: ways[way], **ways} if way else ways


def graph(blocks: list[dict], label=None) -> list[str]:
    """The blocks by their names, each arrow drawn once: `──►` needs the one before ready, `┄┄►` only touches its files.
    It goes in a block of code, where a bar escaped for a table would show its escape."""
    name, left, out = {b["n"]: (label or called)(b).replace("\\|", "|") for b in blocks}, arrows(blocks), []
    alone = set(name) - {n for pair in left for n in pair}
    while left:
        at = min(left)[0]
        line, bare = name[at], True
        while nxt := min((pair for pair in left if pair[0] == at), default=None):
            more = f" {'──►' if left[nxt] else '┄┄►'} {name[nxt[1]]}"
            if not bare and len(line + more) > WIDE:
                break
            line, bare, at = line + more, False, nxt[1]
            del left[nxt]
        out.append(line)
    return out + [name[n] if label else f"{name[n]}   ({T('pack.loose')})" for n in sorted(alone)]


def _compare(ways: dict, one_writer: bool, packs: int) -> list[str]:
    everything = sum(map(len, ways.get("subagents", []))) == packs  # nothing is left for later
    rows = [f"| {'**' * (not k)}{'ABC'[k]} · {T('pack.way.' + way)}{'** ✅' * (not k)} | {T('pack.when.' + ('at_once' if way == 'subagents' and everything else way))} "
            f"| {' → '.join(f'`{call(step)}`' for step in steps)} |" for k, (way, steps) in enumerate(ways.items())]
    return ["", T("pack.ways"), "|---|---|---|", *rows, *(_why_not(one_writer) if len(ways) == 1 else [])]


def _why_not(one_writer: bool) -> list[str]:
    return ["", T("pack.one_writer" if one_writer else "pack.in_series")]


def call(step: list[dict]) -> str:
    """What the author types to run a step."""
    ids = [b["id"] for b in step]
    return f"/pack {ids[0] if len(ids) == 1 else '[' + ', '.join(ids) + ']'}"


def called(b: dict) -> str:
    return " ".join(filter(None, (b["id"], b["icon"], b["name"])))


def plain_name(name: str) -> str:
    """The name of a pack of the plan as a screen says it: what is in brackets is where it came from, and stays in the roadmap."""
    return re.sub(r"\s*\(.*", "", name).strip() or name


def short_name(name: str) -> str:
    """The same, where two of them and an arrow have to fit in a line."""
    return clipped(plain_name(name))


def clipped(name: str) -> str:
    return name if len(name) <= NAME else name[:NAME - 1].rstrip("\\ ") + "…"


def known(now, k: str) -> dict:
    """A pack of the plan, as the screens call it."""
    return {"id": k, "icon": now.stories.get(k, {}).get("icon", ""), "name": short_name(now["all_packs"][k]["name"])}


def _story(b: dict, blocks: list[dict], mean: float | None) -> list[str]:
    size = T("pack.size", n=len(b["ids"])) + (f" · ≈ {short(mean * len(b['ids']))}" if mean else "")
    after = T("pack.after", which=", ".join(called(blocks[n - 1]) for n in b["after"])) if b["after"] else T("pack.free")
    return ["", f"**{called(b)}** · {size}", f"- {T('pack.what', text=b['what'])}",
            f"- {T('pack.first', text=b['first'])} · {after}", f"- {T('pack.end', text=b['end'])}", f"- {T('pack.test', text=b['test'])}", f"- {T('pack.features', ids=' → '.join(b['ids']))}"]


def waiting_rows(held: dict, found: list[dict]) -> list[str]:
    names = {c["id"]: c["name"] for c in found}
    said = lambda w: T("pack.waits", what=", ".join(w)) if isinstance(w, list) else _line(w)
    rows = [f"- ⏸️ {names[i]} ({i}): {said(w)}" for i, w in list(held.items())[:STUCK]]
    return [""] * bool(rows) + rows + ([f"- ⏸️ {T('pack.more', n=len(held) - STUCK)}"] if len(held) > STUCK else [])
