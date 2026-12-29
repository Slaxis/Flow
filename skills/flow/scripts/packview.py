"""The screen of `/pack`: each block by a name and a story (F218), the graph of who waits for whom and the ways to run
them (F219), for the author to decide by, with one suggestion, at the end (F222). Each has an id, `P1`, `P2` (F223). The cut comes from `blocks.py`;
the name and the story are written by the skill, which read the code, and come here with the block they are of."""
from __future__ import annotations

from blocks import arrows, each_once, share, strategies
from energy import short
from lang import T

WIDE = 100    # characters of a line of the graph
NAME = 40     # characters of a name: two of them and an arrow fit in a line
STUCK = 6     # what waits, shown one by one
STORY = ("icon", "name", "what", "first", "end", "test")


def blank(blocks: list[dict], found: list[dict], said: dict) -> list[dict]:
    """The blocks as the cut left them, with the story still to write: what the skill fills and sends back."""
    named = {c["id"]: c for c in found}
    return [{"ids": b["ids"], "after": b["after"], "why": _why(b, named, said), **dict.fromkeys(STORY, "")} for b in blocks]


def _why(b: dict, found: dict, said: dict) -> str:
    tied = T("pack.tied", which=", ".join(f"P{n}" for n in b["after"])) if b["after"] else T("pack.alone")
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
    out = [{**b, **by.get(tuple(b["ids"]), {})} for b in blocks]
    bare = ["[" + ", ".join(b["ids"]) + "]" for b in out if not all(b.get(k) for k in STORY)]
    if bare:
        raise ValueError(T("pack.unnamed", blocks=", ".join(bare), fields=", ".join(STORY)))
    names = [b["name"] for b in out]
    wrong = [n for n in names if len(n) > NAME or names.count(n) > 1]
    if wrong:
        raise ValueError(T("pack.bad_name", names=", ".join(dict.fromkeys(wrong)), most=NAME))
    return out


def _line(text) -> str:
    return " ".join(text.split()) if isinstance(text, str) else ""


def view(title: str, blocks: list[dict], found: list[dict], held: dict, mean: float | None, form: str | None, rest: dict) -> list[str]:
    """`form`: `delegate` shows the first pack, `subagents` the ones that run at once; None, the graph and every strategy. The
    end is the only place that says what to run (F222): the first step of the strategy marked in the table."""
    if not blocks:
        return [T("pack.title", title=title), "", T("pack.nothing"), *waiting_rows(held, found)]
    one_writer = bool(rest["one_writer"])
    ways = strategies(blocks, one_writer)
    if form:
        first, because = ways.get(form, ways["delegate"])[0], ""  # the author chose the form: no reason for another
        shown, table = first, [] if form in ways else _why_not(one_writer)
    else:
        ways, because = _marked(ways, rest["recommend"]), _line(rest["because"])
        first, shown, table = next(iter(ways.values()))[0], blocks, _compare(ways, one_writer)
    return [T("pack.title", title=title), *([] if form else ["", "```", *graph(blocks), "```"]),
            *(line for b in shown for line in _story(b, blocks, mean)), *waiting_rows(held, found), *table,
            "", T("pack.forecast"), "", f"👉 `{call(first)}`" + (f" · {because}" if because else "")]


def _marked(ways: dict, way: str | None) -> dict:
    """The strategy the skill recommends takes the first place, and the mark; with none said, the one of the script."""
    if way and way not in ways:
        raise ValueError(T("pack.no_way", way=way, ways=", ".join(ways)))
    return {way: ways[way], **ways} if way else ways


def graph(blocks: list[dict]) -> list[str]:
    """The blocks by their names, each arrow drawn once: `──►` needs the one before ready, `┄┄►` only touches its files."""
    name, left, out = {b["n"]: called(b) for b in blocks}, arrows(blocks), []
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
    return out + [f"{name[n]}   ({T('pack.loose')})" for n in sorted(alone)]


def _compare(ways: dict, one_writer: bool) -> list[str]:
    everything = "mixed" not in ways  # nothing is left for later
    rows = [f"| {'**' * (not k)}{T('pack.way.' + way)}{'** ✅' * (not k)} | {T('pack.when.' + ('at_once' if way == 'subagents' and everything else way))} "
            f"| {' → '.join(f'`{call(step)}`' for step in steps)} |" for k, (way, steps) in enumerate(ways.items())]
    return ["", T("pack.ways"), "|---|---|---|", *rows, *(_why_not(one_writer) if len(ways) == 1 else [])]


def _why_not(one_writer: bool) -> list[str]:
    return ["", T("pack.one_writer" if one_writer else "pack.in_series")]


def call(step: list[dict]) -> str:
    """What the author types to run a step."""
    ids = [f"P{b['n']}" for b in step]
    return f"/pack {ids[0] if len(ids) == 1 else '[' + ', '.join(ids) + ']'}"


def called(b: dict) -> str:
    return f"P{b['n']} {b['icon']} {b['name']}"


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
