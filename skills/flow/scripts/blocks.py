"""The blocks of `/pack` (F213): the next open features, cut into batches ready to run. Two go in the same block when one
waits for the other or both touch the same file; two blocks run at the same time only when nothing ties them. The skill
reads the code and says the files; the cut is worked out here, the same each time, and is written nowhere."""
from __future__ import annotations

import json
import posixpath
import re
import unicodedata
from pathlib import Path

from energy import short
from lang import T
from track import in_order

LOOK = 12     # how many of the next features that wait for nobody are looked at
MOST = 4      # features in a block: one hand test still covers it
STUCK = 6     # rows shown of what waits
AT_ONCE = 3   # blocks at the same time: of eight batches in a row, two to four could (2026-12-28, eight projects)


def _held(now, i: str, needs: list[str], requests: dict, stuck: set) -> str | None:
    """Why a feature cannot start: somebody is on it, another project owes something, or what it waits for is stuck."""
    if now["state"][i] == "doing":
        return T("pack.underway")
    asked = [f"{r} ({to})" for r, (to, ids) in requests.items() if r in needs or i in ids]
    what = asked or [d for d in needs if d in stuck]
    return T("pack.waits", what=", ".join(what)) if what else None


def candidates(now, requests: dict[str, str]) -> list[dict]:
    """The next features in the order of the plan, with what each waits for. `requests`: the open ones, R<n> → project."""
    out, stuck = [], set()
    for i in in_order(now, [*(now.get("track") or {"ids": []})["ids"], *now["features"]]):
        if len(out) - len(stuck) == LOOK:
            break
        typed = re.findall(r"\b[A-Z]+\d+[a-z]?\b", now["deps"].get(i, ""))
        held = _held(now, i, typed, requests, stuck)
        if held:
            stuck.add(i)
        out.append({"id": i, "name": now["names"].get(i) or now["titles"].get(i, "")[:80], "words": now["titles"].get(i, ""),
                    "waits": [d for d in typed if d in now["state"]], "held": held})
    here = {c["id"] for c in out}
    for c in out:
        c["waits"] = [d for d in c["waits"] if d in here]
    return out


def answers(raw: bytes, found: list[dict], root: Path) -> dict:
    """What the skill read of each candidate: `{"F1": {"files": [...]}, "F2": {"hold": "the question"}}`."""
    try:
        said = json.loads(raw.decode("utf-8-sig"), object_pairs_hook=_once)
    except (json.JSONDecodeError, UnicodeDecodeError):
        raise ValueError(T("pack.no_json")) from None
    if not isinstance(said, dict):
        raise ValueError(T("pack.no_json"))
    strangers = sorted(set(said) - {c["id"] for c in found})
    if strangers:
        raise ValueError(T("pack.stranger", ids=", ".join(strangers)))
    missing = [c["id"] for c in found if not c["held"] and not _answered(said.get(c["id"]))]  # a question holds, files or not
    if missing:
        raise ValueError(T("pack.missing", ids=", ".join(missing)))
    return {i: {"files": [_inside(f, root) for f in a.get("files") or []], "hold": (a.get("hold") or "").strip()}
            for i, a in said.items() if _answered(a)}


def _once(pairs: list) -> dict:
    twice = [k for n, (k, _) in enumerate(pairs) if k in [j for j, _ in pairs[:n]]]
    if twice:
        raise ValueError(T("pack.twice", ids=", ".join(twice)))
    return dict(pairs)


def _answered(a) -> bool:
    """The files, or a question that holds it; of the two, what is there has to be well written."""
    text = lambda v: isinstance(v, str) and bool(v.strip())
    if not isinstance(a, dict) or not isinstance(a.get("hold", ""), str):
        return False
    files = a.get("files", [])
    return isinstance(files, list) and all(map(text, files)) and bool(files or text(a.get("hold")))


def _inside(file: str, root: Path) -> str:
    """The path of a file in the project, when it came whole, as a search tool gives it."""
    said = file.strip().replace("\\", "/")
    for top in (root.as_posix(), root.resolve().as_posix()):
        if _path(said) == _path(top) or _path(said).startswith(_path(top) + "/"):
            return posixpath.relpath(posixpath.normpath(said)[len(top):] or "/", "/")
    return said


def _path(file: str) -> str:
    """One spelling for each file: the bars, the case, the accents, and a pattern (`src/*`) as the folder it is in."""
    folder = re.split(r"[^/]*[*?]", unicodedata.normalize("NFC", file.strip().replace("\\", "/")), maxsplit=1)[0]
    return posixpath.normpath(folder).lower()


def share(a: list[str], b: list[str]) -> list[str]:
    """The files both name; a folder holds everything under it."""
    under = lambda x, y: y == "." or x == y or x.startswith(y + "/")
    return [f for f in a if any(under(_path(f), _path(g)) or under(_path(g), _path(f)) for g in b)]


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


def _grow(left: list[str], deps: dict[str, set], tied) -> list[str]:
    """The next block, taken out of `left`: the first one, and those tied to it that wait for nobody outside."""
    block = [left.pop(0)]
    while len(block) < MOST:
        nxt = next((i for i in left if not deps[i] & set(left) and any(tied(i, j) for j in block)), None)
        if nxt is None:
            break
        left.remove(nxt)
        block.append(nxt)
    return block


def cut(ids: list[str], deps: dict[str, set], touches: dict, held: dict) -> tuple[list[dict], dict]:
    """The blocks, each with the numbers of the ones it comes after; and what stays out, with why."""
    tied = lambda i, j: i in deps[j] or j in deps[i] or bool(share(touches[i]["files"], touches[j]["files"]))
    left, out = _ready(ids, deps, held)
    blocks: list[dict] = []
    while left:
        block = _grow(left, deps, tied)
        after = [n for n, b in enumerate(blocks, 1) if any(tied(i, j) for i in block for j in b["ids"])]
        blocks.append({"ids": block, "after": after})
    return blocks, out


def form_of(flags: dict[str, bool]) -> str | None:
    typed = [f for f in ("delegate", "subagents") if flags.get(f)]
    if len(typed) > 1:
        raise ValueError(T("pack.one_form"))
    return typed[0] if typed else None


def propose(found: list[dict], said: dict) -> tuple[list[dict], dict]:
    held = {c["id"]: c["held"] or T("pack.asks", what=said[c["id"]]["hold"]) for c in found
            if c["held"] or said[c["id"]].get("hold")}
    return cut([c["id"] for c in found], {c["id"]: set(c["waits"]) for c in found}, said, held)


def _why(block: list[str], found: dict, said: dict, after: list[int]) -> str:
    """What ties the block: the files two of its features name, and who waits for whom."""
    files = [f for i in block for j in block if i != j for f in share(said[i]["files"], said[j]["files"])]
    seen = list({_path(f): f for f in files}.values())
    waits = [T("pack.depends", id=i, on=", ".join(d for d in found[i]["waits"] if d in block))
             for i in block if set(found[i]["waits"]) & set(block)]
    same = [T("pack.same", files=", ".join(f"`{f}`" for f in seen[:3]) + ("…" if len(seen) > 3 else ""))] if seen else []
    return " · ".join(same + waits) or (T("pack.tied", which=", ".join(map(str, after))) if after else T("pack.alone"))


def order(ids: list[str], flag: str) -> str:
    return f"/feature {ids[0] if len(ids) == 1 else '[' + ', '.join(ids) + ']'} --{flag}"


def pack_table(title: str, found: list[dict], said: dict, mean: float | None, form: str | None) -> list[str]:
    """The screen of `/pack`. `form`: `delegate` shows one block, `subagents` the ones that run at once, None all."""
    blocks, held = propose(found, said)
    for n, b in enumerate(blocks, 1):
        b["n"] = n
    named = {c["id"]: c for c in found}
    free = [b for b in blocks if not b["after"]][:AT_ONCE]
    shown = {"subagents": free, "delegate": blocks[:1]}.get(form, blocks)
    return [T("pack.title", title=title), "", *([] if blocks else [T("pack.nothing")]),
            T("pack.columns"), "|:-:|---|---|:-:|--:|", *(_row(b, named, said, mean) for b in shown), *_waiting(held, named),
            *(_commands(shown, free, form) if blocks else [])]


def _row(b: dict, named: dict, said: dict, mean: float | None) -> str:
    cost = f"≈ {short(mean * len(b['ids']))}" if mean else "—"
    return (f"| **{b['n']}** | {' → '.join(f'**{i}** ' + named[i]['name'] for i in b['ids'])} | "
            f"{_why(b['ids'], named, said, b['after'])} | {', '.join(map(str, b['after'])) or '–'} | {cost} |")


def _waiting(held: dict, named: dict) -> list[str]:
    said = lambda w: T("pack.waits", what=", ".join(w)) if isinstance(w, list) else _cell(w)
    rows = [f"| ⏸️ | **{i}** {named[i]['name']} | {said(w)} | | |" for i, w in list(held.items())[:STUCK]]
    return rows + ([f"| ⏸️ | {T('pack.more', n=len(held) - STUCK)} | | | |"] if len(held) > STUCK else [])


def _commands(shown: list[dict], free: list[dict], form: str | None) -> list[str]:
    in_series = ["", *(f"{b['n']}. `{order(b['ids'], 'delegate')}`" for b in shown)]
    if form == "delegate" or len(free) < 2:
        return in_series + (["", T("pack.in_series")] if form == "subagents" else [])
    at_once = ["", T("pack.at_once", which=", ".join(str(b["n"]) for b in free),
                     run=order([i for b in free for i in b["ids"]], "subagents"))]
    return at_once if form == "subagents" else in_series + at_once


def _cell(text: str) -> str:
    return " ".join(text.replace("|", "\\|").split())
