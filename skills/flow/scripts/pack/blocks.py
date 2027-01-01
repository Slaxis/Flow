"""The blocks of `/pack` (F213): the next open features, cut into batches ready to run. Two go in the same block when one
waits for the other or both touch the same file; two blocks run at the same time only when nothing ties them. The skill
reads the code and says the files; the cut is worked out here, the same each time, the last proposal is kept by `proposal.py`."""
from __future__ import annotations

import json
import posixpath
import re
import unicodedata
from pathlib import Path

from sources.lang import T
from project.releases import taken
from project.track import in_order

LOOK = 12     # how many of the next features that wait for nobody are looked at
MOST = 4      # features in a block: one hand test still covers it
OPENS = "🤖"   # in the cell of dependencies: the work of the feature is to open agents, and only the session can build it (F254)
AT_ONCE = 3   # blocks at the same time: of eight batches in a row, two to four could (2026-12-28, eight projects)


def before(i: str, needs: list[str], requests: dict, stuck: set) -> list[str]:
    """What has to come before a feature: another project owes something, or what it waits for is stuck."""
    return [f"{r} ({to})" for r, (to, ids) in requests.items() if r in needs or i in ids] or [d for d in needs if d in stuck]


def asked_first(i: str, needs: list[str], requests: dict, stuck: set) -> str | None:
    what = before(i, needs, requests, stuck)
    return T("pack.waits", what=", ".join(what)) if what else None


def needs_of(now, i: str) -> list[str]:
    """The ids its cell of dependencies names, each once."""
    return list(dict.fromkeys(re.findall(r"\b[A-Z]+\d+[a-z]?\b", now["deps"].get(i, ""))))


def opens_agents(now, i: str) -> bool:
    """What the plan says of it, in the cell a reader of the checklist sees; never worked out from the words of the feature."""
    return OPENS in now["deps"].get(i, "")


def candidates(now, requests: dict[str, str]) -> list[dict]:
    """The next features that no open release took, in the order of the plan, with what each waits for. `requests`: the open ones,
    R<n> → project."""
    out, stuck, theirs = [], set(now.yours), taken(now)
    for i in in_order(now, [*(now.get("track") or {"ids": []})["ids"], *now["features"]]):
        if sum(not c["held"] for c in out) == LOOK:
            break
        if i in theirs:  # its release builds it first
            stuck.add(i)
            continue
        typed = needs_of(now, i)
        held = T("pack.underway") if now["state"][i] == "doing" else asked_first(i, typed, requests, stuck)
        if held:
            stuck.add(i)
        out.append({"id": i, "name": now["names"].get(i) or now["titles"].get(i, "")[:80], "words": now["titles"].get(i, ""),
                    "waits": [d for d in typed if d in now["state"]], "held": held, **({"opens_agents": True} if opens_agents(now, i) else {})})
    here = {c["id"] for c in out}
    for c in out:
        c["waits"] = [d for d in c["waits"] if d in here]
    return out


def answers(raw: bytes, found: list[dict], root: Path) -> tuple[dict, dict]:
    """What the skill read of each candidate, `{"F1": {"files": [...]}, "F2": {"hold": "the question"}}`, and what is of
    them all: `blocks`, their stories, once it has them, `one_writer`, the way it recommends, `because` of what, and the `release` with what the author `sees` of it. `opens_agents` marks a feature an agent cannot build, here or in the plan."""
    try:
        said = json.loads(raw.decode("utf-8-sig"), object_pairs_hook=_once)
    except (json.JSONDecodeError, UnicodeDecodeError):
        raise ValueError(T("pack.no_json")) from None
    if not isinstance(said, dict):
        raise ValueError(T("pack.no_json"))
    rest = _of_all(said)
    strangers = sorted(set(said) - {c["id"] for c in found})
    if strangers:
        raise ValueError(T("pack.stranger", ids=", ".join(strangers)))
    marked = {c["id"] for c in found if c.get("opens_agents")}
    missing = [c["id"] for c in found if not c["held"] and not _answered(said.get(c["id"]))]  # a question holds, files or not
    if missing:
        raise ValueError(T("pack.missing", ids=", ".join(missing)))
    return {i: {"files": [_inside(f, root) for f in a.get("files") or []], "hold": (a.get("hold") or "").strip(),
                "alone": a.get("opens_agents", False) or i in marked}
            for i, a in said.items() if _answered(a)}, rest


def _of_all(said: dict) -> dict:
    """What the answer says of the whole, taken out of it: what is left has the ids of features for keys."""
    rest = {k: said.pop(k, None) for k in ("blocks", "one_writer", "recommend", "because", "release", "sees")}
    if not isinstance(rest["one_writer"], (bool, type(None))) or not all(isinstance(rest[k], (str, type(None))) for k in ("recommend", "because", "release", "sees")):
        raise ValueError(T("pack.no_json"))
    return rest


def _once(pairs: list) -> dict:
    twice = [k for n, (k, _) in enumerate(pairs) if k in [j for j, _ in pairs[:n]]]
    if twice:
        raise ValueError(T("pack.twice", ids=", ".join(twice)))
    return dict(pairs)


def _answered(a) -> bool:
    """The files, or a question that holds it; of the two, what is there has to be well written."""
    text = lambda v: isinstance(v, str) and bool(v.strip())
    if not isinstance(a, dict) or not isinstance(a.get("hold", ""), str) or not isinstance(a.get("opens_agents", False), bool):
        return False
    files = a.get("files", [])
    return isinstance(files, list) and all(map(text, files)) and bool(files or text(a.get("hold")))


def _inside(file: str, root: Path) -> str:
    """The path of a file in the project, when it came whole, as a search tool gives it."""
    said = file.strip().replace("\\", "/")
    whole = Path(posixpath.normpath(said))
    if whole.is_absolute():
        top = spelled(root.resolve().as_posix())
        for folder in (*reversed(whole.parents), whole):  # each folder is resolved, never the file: a link inside keeps its name
            if spelled(folder.resolve().as_posix()) == top:
                return whole.relative_to(folder).as_posix()
    return said


def spelled(file: str) -> str:
    """One spelling for each file: the bars, the case, the accents, and a pattern (`src/*`) as the folder it is in."""
    folder = re.split(r"[^/]*[*?]", unicodedata.normalize("NFC", file.strip().replace("\\", "/")), maxsplit=1)[0]
    return posixpath.normpath(folder).lower()


def share(a: list[str], b: list[str]) -> list[str]:
    """The files both name; a folder holds everything under it."""
    under = lambda x, y: y == "." or x == y or x.startswith(y + "/")
    return [f for f in a if any(under(spelled(f), spelled(g)) or under(spelled(g), spelled(f)) for g in b)]


def each_once(files: list[str]) -> list[str]:
    """One spelling of each file, for saying them."""
    return list({spelled(f): f for f in files}.values())


def _ready(ids: list[str], deps: dict[str, set], held: dict) -> tuple[list[str], dict]:
    """What can be built, and what cannot: the ones held, and whoever waits for them."""
    out, left = dict(held), []
    for i in ids:
        stuck = [d for d in ids if d in deps[i] and d in out]
        if i not in out and stuck:
            out[i] = stuck
        elif i not in out:
            left.append(i)
    return left, out


def _grow(left: list[str], deps: dict[str, set], tied, alone: set, most: int) -> list[str]:
    """The next block, taken out of `left`: the first one, and those tied to it that wait for nobody outside."""
    block = [left.pop(0)]
    while len(block) < most and block[0] not in alone:
        nxt = next((i for i in left if i not in alone and not deps[i] & set(left) and any(tied(i, j) for j in block)), None)
        if nxt is None:
            break
        left.remove(nxt)
        block.append(nxt)
    return block


def cut(ids: list[str], deps: dict[str, set], touches: dict, held: dict, most: int = MOST) -> tuple[list[dict], dict]:
    """The blocks, each with the numbers of the ones it comes after, and of those the ones it `needs`: the others only
    touch the same files. And what stays out, with why. A feature marked `alone` is a block by itself; `most`, the features of one."""
    alone = {i for i in ids if touches.get(i, {}).get("alone")}
    tied = lambda i, j: i in deps[j] or j in deps[i] or bool(share(touches[i]["files"], touches[j]["files"]))
    left, out = _ready(ids, deps, held)
    blocks: list[dict] = []
    while left:
        block = _grow(left, deps, tied, alone, most)
        after = [n for n, b in enumerate(blocks, 1) if any(tied(i, j) for i in block for j in b["ids"])]
        needs = [n for n in after if any(deps[i] & set(blocks[n - 1]["ids"]) for i in block)]
        blocks.append({"n": len(blocks) + 1, "ids": block, "after": after, "needs": needs, "alone": block[0] in alone})
    return blocks, out


def arrows(blocks: list[dict]) -> dict[tuple[int, int], bool]:
    """Who comes before whom, True when the second needs the first ready. An arrow the others already say is left out: a need, only
    when other needs say it."""
    before, needed = _before(blocks, "after"), _before(blocks, "needs")
    said = lambda m, b: any(m in needed[other] for other in b["needs"]) if m in b["needs"] else any(m in before[other] for other in b["after"])
    return {(m, b["n"]): m in b["needs"] for b in blocks for m in b["after"] if not said(m, b)}


def _before(blocks: list[dict], tie: str) -> dict[int, set]:
    """Everything that comes before each block, near or far, by this tie."""
    out: dict[int, set] = {}
    for b in blocks:
        out[b["n"]] = set(b[tie]).union(*(out[m] for m in b[tie]))
    return out


def waves(blocks: list[dict], at_once: int | None = AT_ONCE) -> list[list[dict]]:
    """The blocks in steps: the ones ready at the same time go together, `at_once` at most, the others one by one. The order
    typed takes nobody's company away: one of the session goes before the only free one when that frees another to go with it."""
    done, left, out = set(), list(blocks), []
    while left:
        ready = [b for b in left if set(b["after"]) <= done]
        free = [b for b in ready if not b["alone"]][:at_once]
        step = free if len(free) > 1 else [_opens_the_way(ready, left, blocks) if free else ready[0]]
        out.append(step)
        done |= {b["n"] for b in step}
        left = [b for b in left if b["n"] not in done]
    return out


def _opens_the_way(ready: list[dict], left: list[dict], blocks: list[dict]) -> dict:
    """With one free block alone in its step: the one of the session that somebody else waits for, and nobody but the session
    holds. With none, the first in the order."""
    done = {b["n"] for b in blocks} - {b["n"] for b in left}
    for b in left:  # each comes after the ones it waits for: one pass is enough
        if b["alone"] and set(b["after"]) <= done:
            done.add(b["n"])
    before = _before(blocks, "after")
    freed = [before[b["n"]] for b in left if not b["alone"] and b not in ready and set(b["after"]) <= done]
    return next((b for b in ready if b["alone"] and freed and b["n"] in freed[0]), ready[0])


def strategies(blocks: list[dict], one_writer: bool) -> dict[str, list[list[dict]]]:
    """The ways to run them that fit here, the one to recommend first: each a list of steps, a step being one command."""
    steps, found = waves(blocks), {"delegate": [[b] for b in blocks]}
    if one_writer or len(steps) == len(blocks):
        return found
    if len(steps[0]) > 1:
        found = {"subagents": steps[:1], **found}
    return {"mixed": steps, **found} if len(steps) > 1 else found


def form_of(flags: dict[str, bool]) -> str | None:
    typed = [f for f in ("delegate", "subagents") if flags.get(f)]
    if len(typed) > 1:
        raise ValueError(T("pack.one_form"))
    return typed[0] if typed else None


def propose(found: list[dict], said: dict, most: int = MOST) -> tuple[list[dict], dict]:
    held = {c["id"]: c["held"] or T("pack.asks", what=said[c["id"]]["hold"]) for c in found
            if c["held"] or said[c["id"]].get("hold")}
    return cut([c["id"] for c in found], {c["id"]: set(c["waits"]) for c in found}, said, held, most)
