"""The screen of `/pack` (F218): each block by a name and a story the author can decide by. The cut comes from `blocks.py`;
the name and the lines are written by the skill, which read the code, and come here with the block they are of."""
from __future__ import annotations

from blocks import AT_ONCE, share, spelled
from energy import short
from lang import T

NAME = 40     # characters of a name: two of them and an arrow fit in a line
STUCK = 6     # what waits, shown one by one
STORY = ("icon", "name", "what", "first", "end")


def blank(blocks: list[dict], found: list[dict], said: dict) -> list[dict]:
    """The blocks as the cut left them, with the story still to write: what the skill fills and sends back."""
    named = {c["id"]: c for c in found}
    return [{"ids": b["ids"], "after": b["after"], "why": _why(b, named, said), **dict.fromkeys(STORY, "")} for b in blocks]


def _why(b: dict, found: dict, said: dict) -> str:
    """What ties the block: the files two of its features name, and who waits for whom."""
    files = [f for i in b["ids"] for j in b["ids"] if i != j for f in share(said[i]["files"], said[j]["files"])]
    seen = list({spelled(f): f for f in files}.values())
    waits = [T("pack.depends", id=i, on=", ".join(on)) for i in b["ids"] if (on := [d for d in found[i]["waits"] if d in b["ids"]])]
    same = [T("pack.same", files=", ".join(seen[:3]) + ("…" if len(seen) > 3 else ""))] if seen else []
    tied = T("pack.tied", which=", ".join(map(str, b["after"]))) if b["after"] else T("pack.alone")
    return " · ".join(same + waits) or tied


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


def view(title: str, blocks: list[dict], found: list[dict], held: dict, mean: float | None, form: str | None) -> list[str]:
    """`form`: `delegate` shows one block, `subagents` the ones that run at once, None all."""
    free = [b for b in blocks if not b["after"]][:AT_ONCE]
    shown = {"subagents": free, "delegate": blocks[:1]}.get(form, blocks)
    return [T("pack.title", title=title), *([] if blocks else ["", T("pack.nothing")]),
            *(line for b in shown for line in _story(b, blocks, mean)), *_waiting(held, {c["id"]: c["name"] for c in found}),
            *(_commands(shown, free, form) if blocks else [])]


def called(b: dict) -> str:
    return f"{b['icon']} {b['name']}"


def _story(b: dict, blocks: list[dict], mean: float | None) -> list[str]:
    size = T("pack.size", n=len(b["ids"])) + (f" · ≈ {short(mean * len(b['ids']))}" if mean else "")
    after = T("pack.after", which=", ".join(called(blocks[n - 1]) for n in b["after"])) if b["after"] else T("pack.free")
    return ["", f"**{called(b)}** · {size}", f"- {T('pack.what', text=b['what'])}",
            f"- {T('pack.first', text=b['first'])} · {after}", f"- {T('pack.end', text=b['end'])}"]


def _waiting(held: dict, names: dict) -> list[str]:
    said = lambda w: T("pack.waits", what=", ".join(w)) if isinstance(w, list) else _line(w)
    rows = [f"- ⏸️ {names[i]} ({i}): {said(w)}" for i, w in list(held.items())[:STUCK]]
    return [""] * bool(rows) + rows + ([f"- ⏸️ {T('pack.more', n=len(held) - STUCK)}"] if len(held) > STUCK else [])


def order(ids: list[str], flag: str) -> str:
    return f"/feature {ids[0] if len(ids) == 1 else '[' + ', '.join(ids) + ']'} --{flag}"


def _commands(shown: list[dict], free: list[dict], form: str | None) -> list[str]:
    in_series = ["", T("pack.copy"), *(f"- {called(b)}: `{order(b['ids'], 'delegate')}`" for b in shown)]
    if form == "delegate" or len(free) < 2:
        return in_series + (["", T("pack.in_series")] if form == "subagents" else [])
    at_once = ["", T("pack.at_once", which=", ".join(map(called, free)),
                     run=order([i for b in free for i in b["ids"]], "subagents"))]
    return at_once if form == "subagents" else in_series + at_once
