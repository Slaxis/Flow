"""How a batch is shared out among agents (F200): `/feature [ids] --subagents`, shown in the plan before the yes. The cut is
the one of `/pack` (`blocks.py`): the cheapest split keeps together what touches the same files or waits for each other, since
each agent reads the project again; the most parallel one (`--subagents max`) is the same cut with one feature in each block."""
from __future__ import annotations

import re

from pack.blocks import AT_ONCE, MOST, asked_first, each_once, needs_of, opens_agents, propose, share, waves
from ledger.energy import short
from sources.lang import T
from pack.packview import inside, waiting_rows
from project.track import in_order

MAX = "max"  # of `--subagents`, for one call: the most parallel split


def batch(now, typed: str, requests: dict) -> list[dict]:
    """The features typed, each after the ones it waits for, in the shape of the candidates of `/pack`. What waits for a
    feature that is neither built nor in the batch is held; one underway is of this batch, and is not."""
    known = {i.lower(): i for i in now["state"]}
    asked = list(dict.fromkeys(re.findall(r"[^\s,\[\]]+", typed)))
    ids = in_order(now, [known[i.lower()] for i in asked if i.lower() in known])
    wrong = [i if i.lower() not in known else f"{known[i.lower()]} ({now['state'][known[i.lower()]]})"
             for i in asked if known.get(i.lower()) not in ids]
    if wrong or not asked:
        raise ValueError(T("split.not_open", ids=", ".join(wrong) or "—"))
    mine = {known[i.lower()] for i in asked}
    return [_candidate(now, i, requests, mine, {*ids, *now.yours} - mine) for i in ids if i in mine]


def _candidate(now, i: str, requests: dict, mine: set, outside: set) -> dict:
    needs = needs_of(now, i)
    return {"id": i, "name": now["names"].get(i) or now["titles"].get(i, "")[:80], "words": now["titles"].get(i, ""),
            "waits": [d for d in needs if d in mine], "held": asked_first(i, needs, requests, outside),
            **({"opens_agents": True} if opens_agents(now, i) else {})}


def share_out(found: list[dict], said: dict, most_parallel: bool = False) -> tuple[list[dict], list[list[dict]], dict]:
    """The blocks, the steps they run in, and what stays out. One agent for each block, but the ones of the session."""
    blocks, held = propose(found, said, 1 if most_parallel else MOST)
    return blocks, waves(blocks, None if most_parallel else AT_ONCE), held


def view(found: list[dict], said: dict, one_writer: bool, most_parallel: bool, mean: float | None) -> list[str]:
    blocks, steps, held = share_out(found, said, most_parallel)
    if not blocks:
        return [T("pack.nothing").rstrip(), *waiting_rows(held, found)]
    named = {c["id"]: c for c in found}
    mine, theirs = ((0, 0), (0, 0)) if one_writer else (_size(blocks, steps), _size(*share_out(found, said, not most_parallel)[:2]))
    agents = mine[0]
    cost = f" · ≈ {short(mean * sum(len(b['ids']) for b in blocks))}" if mean else ""
    body = _table(blocks, steps, named, said) if agents else _series(blocks, named, said, one_writer, theirs[0])
    title = T("split.title", agents=_said(agents), most=max(sum(not b["alone"] for b in step) for step in steps)) if agents else _said(0)
    return [f"**🤖 {title}** · {T('split.most' if most_parallel else 'split.cheap')}{cost}", "", *body,
            *_other(most_parallel, mine, theirs), *waiting_rows(held, found)]


def _size(blocks: list[dict], steps: list[list[dict]]) -> tuple[int, int]:
    """How many agents are opened, and in how many steps. When nothing runs at the same time, none: this session
    builds, and nobody reads the project again."""
    return 0 if len(steps) == len(blocks) else sum(not b["alone"] for b in blocks), len(steps)


def _said(agents: int) -> str:
    return T("split.agents", n=agents) if agents else T("split.none")


def _table(blocks: list[dict], steps: list[list[dict]], named: dict, said: dict) -> list[str]:
    who = {b["n"]: str(k) for k, b in enumerate((b for b in blocks if not b["alone"]), 1)}
    return [T("split.columns"), "|:-:|:-:|---|---|",
            *(f"| {n} | {who.get(b['n'], T('split.session'))} | {', '.join(b['ids'])} | {_why(b, steps[:n - 1], blocks, named, said)} |"
              for n, step in enumerate(steps, 1) for b in step)]


def _series(blocks: list[dict], named: dict, said: dict, one_writer: bool, elsewhere: int) -> list[str]:
    """`elsewhere`: the agents of the other form. With some, it is this split that has nothing at the same time, not the batch."""
    ids = ", ".join(i for i in named if any(i in b["ids"] for b in blocks))  # in the order of the batch
    why = [] if one_writer else [f"- {', '.join(b['ids'])}: {_why(b, [], blocks, named, said)}" for b in blocks]
    first = "pack.one_writer" if one_writer else "split.in_series" if elsewhere else "split.one_at_a_time"
    return [T(first) + " " + T("split.series", ids=ids), *why]


def _why(b: dict, gone: list[list[dict]], blocks: list[dict], named: dict, said: dict) -> str:
    """What keeps the block together, and what makes it wait: each one it is tied to, or else the steps `gone` before it. The first
    of those tied waits for nothing."""
    after = [T("split.after", ids=", ".join(o["ids"]), why=_between(b, o, named, said)) for o in blocks if o["n"] in b["after"]]
    turn = [] if after or b["alone"] else _turn(gone)
    whole = " · ".join(filter(None, [inside(b, named, said), *after, *turn])) or T("pack.free" if any(b["n"] in o["after"] for o in blocks) else "pack.alone")
    return whole.replace("|", "\\|")


def _turn(gone: list[list[dict]]) -> list[str]:
    """Why one that waits for nobody was not in the steps before: they were full, or of this session."""
    mine = [i for step in gone for b in step if b["alone"] for i in b["ids"]]
    full = any(not b["alone"] for step in gone for b in step)
    return [T("split.turn", n=AT_ONCE)] * full + [T("split.session_first", ids=", ".join(mine))] * bool(mine)


def _between(b: dict, before: dict, named: dict, said: dict) -> str:
    waits = [T("pack.depends", id=i, on=", ".join(on)) for i in b["ids"] if (on := [d for d in named[i]["waits"] if d in before["ids"]])]
    files = each_once([f for i in b["ids"] for j in before["ids"] for f in share(said[i]["files"], said[j]["files"])])
    return " · ".join(waits + ([T("pack.same", files=", ".join(files[:3]) + "…" * (len(files) > 3))] if files else []))


def _other(most_parallel: bool, mine: tuple, theirs: tuple) -> list[str]:
    """What the other form would open, when it is another split: the choice is the author's."""
    if theirs == mine or not theirs[0] and not mine[0]:
        return []
    return ["", T("split.other_cheap" if most_parallel else "split.other_most", agents=_said(theirs[0]))]
