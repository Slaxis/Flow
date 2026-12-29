"""The screen of `/pack`: each block by a name and a story (F218), the graph of who waits for whom and the ways to run
them (F219), for the author to decide by. The cut comes from `blocks.py`;
the name and the story are written by the skill, which read the code, and come here with the block they are of."""
from __future__ import annotations

from blocks import arrows, share, spelled, strategies
from energy import short
from lang import T

WIDE = 96     # characters of a line of the graph
NAME = 40     # characters of a name: two of them and an arrow fit in a line
STUCK = 6     # what waits, shown one by one
STORY = ("icon", "name", "what", "first", "end")


def blank(blocks: list[dict], found: list[dict], said: dict) -> list[dict]:
    """The blocks as the cut left them, with the story still to write: what the skill fills and sends back."""
    named = {c["id"]: c for c in found}
    return [{"ids": b["ids"], "after": b["after"], "why": _why(b, named, said), **dict.fromkeys(STORY, "")} for b in blocks]


def _why(b: dict, found: dict, said: dict) -> str:
    tied = T("pack.tied", which=", ".join(map(str, b["after"]))) if b["after"] else T("pack.alone")
    return inside(b, found, said) or tied


def inside(b: dict, found: dict, said: dict) -> str:
    """What ties the block: the files two of its features name, and who waits for whom. A block of one has nothing to tie."""
    files = [f for i in b["ids"] for j in b["ids"] if i != j for f in share(said[i]["files"], said[j]["files"])]
    seen = list({spelled(f): f for f in files}.values())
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


def view(title: str, blocks: list[dict], found: list[dict], held: dict, mean: float | None, form: str | None,
         one_writer: bool = False) -> list[str]:
    """`form`: `delegate` shows the first block, `subagents` the ones that run at once; None, the graph and every strategy."""
    if not blocks:
        return [T("pack.title", title=title), "", T("pack.nothing"), *waiting_rows(held, found)]
    ways = strategies(blocks, one_writer)
    if form:
        steps = ways.get(form, ways["delegate"])[:1]
        shown, close = steps[0], _copy(steps) + ([] if form in ways else _why_not(one_writer))
    else:
        shown, close = blocks, _compare(ways, one_writer) + _copy(next(iter(ways.values()))) + _others(ways)
    return [T("pack.title", title=title), *([] if form else ["", "```", *graph(blocks), "```"]),
            *(line for b in shown for line in _story(b, blocks, mean)), *waiting_rows(held, found), *close]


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
    rows = [f"| {'**' * (not k)}{T('pack.way.' + way)}{'** ✅' * (not k)} | {T('pack.when.' + ('at_once' if way == 'subagents' and k == 0 else way), path=_path(steps))} | {len(steps)} |"
            for k, (way, steps) in enumerate(ways.items())]
    return ["", T("pack.ways"), "|---|---|--:|", *rows, *(_why_not(one_writer) if len(ways) == 1 else [])]


def _path(steps: list[list[dict]]) -> str:
    return " → ".join(" + ".join(map(called, step)) for step in steps).replace("|", "\\|")


def _why_not(one_writer: bool) -> list[str]:
    return ["", T("pack.one_writer" if one_writer else "pack.in_series")]


def _copy(steps: list[list[dict]]) -> list[str]:
    return ["", T("pack.copy"), *(f"{n}. {' + '.join(map(called, step))}: `{order(step)}`" for n, step in enumerate(steps, 1))]


def _others(ways: dict) -> list[str]:
    """The commands of the strategies not recommended, one line each: the choice is the author's."""
    rows = [f"- {T('pack.way.' + way)}: {' → '.join(f'`{order(step)}`' for step in steps)}" for way, steps in list(ways.items())[1:]]
    return ["", T("pack.others"), *rows] if rows else []


def order(step: list[dict]) -> str:
    """The command of a step. A feature that opens agents is built by the session itself: an agent may open none."""
    ids = [i for b in step for i in b["ids"]]
    flag = " --subagents" if len(step) > 1 else "" if step[0]["alone"] else " --delegate"
    return f"/feature {ids[0] if len(ids) == 1 else '[' + ', '.join(ids) + ']'}{flag}"


def called(b: dict) -> str:
    return f"{b['icon']} {b['name']}"


def _story(b: dict, blocks: list[dict], mean: float | None) -> list[str]:
    size = T("pack.size", n=len(b["ids"])) + (f" · ≈ {short(mean * len(b['ids']))}" if mean else "")
    after = T("pack.after", which=", ".join(called(blocks[n - 1]) for n in b["after"])) if b["after"] else T("pack.free")
    return ["", f"**{called(b)}** · {size}", f"- {T('pack.what', text=b['what'])}",
            f"- {T('pack.first', text=b['first'])} · {after}", f"- {T('pack.end', text=b['end'])}"]


def waiting_rows(held: dict, found: list[dict]) -> list[str]:
    names = {c["id"]: c["name"] for c in found}
    said = lambda w: T("pack.waits", what=", ".join(w)) if isinstance(w, list) else _line(w)
    rows = [f"- ⏸️ {names[i]} ({i}): {said(w)}" for i, w in list(held.items())[:STUCK]]
    return [""] * bool(rows) + rows + ([f"- ⏸️ {T('pack.more', n=len(held) - STUCK)}"] if len(held) > STUCK else [])
