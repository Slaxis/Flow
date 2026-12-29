"""The blocks of `/pack` (F213): the next open features, cut into batches ready to run. Two go in the same block when one
waits for the other or both touch the same file; two blocks run at the same time only when nothing ties them. The skill
reads the code and says the files; the cut is worked out here, the same each time, and is written nowhere."""
from __future__ import annotations

import json
import posixpath
import re

from energy import short
from lang import T
from track import in_order

LOOK = 12     # how many of the next features are looked at
MOST = 4      # features in a block: one hand test still covers it
AT_ONCE = 3   # blocks at the same time: of eight batches in a row, two to four could (2026-12-28, eight projects)


def candidates(now, requests: dict[str, str]) -> list[dict]:
    """The next features in the order of the plan, with what each waits for. `requests`: the open ones, R<n> → project."""
    out = []
    for i in in_order(now, [*(now.get("track") or {"ids": []})["ids"], *now["features"]])[:LOOK]:
        typed = re.findall(r"\b[A-Z]+\d+[a-z]?\b", now["deps"].get(i, ""))
        asked = [f"{r} ({to})" for r, (to, ids) in requests.items() if r in typed or i in ids]
        held = T("pack.underway") if now["state"][i] == "doing" else \
            T("pack.waits", what=", ".join(asked)) if asked else None
        out.append({"id": i, "name": now["names"].get(i) or now["titles"].get(i, "")[:80], "words": now["titles"].get(i, ""),
                    "waits": [d for d in typed if d in now["state"]], "held": held})
    held = {c["id"] for c in out if c["held"]}
    here = {c["id"] for c in out}
    for c in out:
        c["waits"] = [d for d in c["waits"] if d in here]
        if not c["held"] and held & set(c["waits"]):
            c["held"] = T("pack.waits", what=", ".join(d for d in c["waits"] if d in held))
            held.add(c["id"])
    return out


def answers(raw: bytes, found: list[dict]) -> dict:
    """What the skill read of each candidate: `{"F1": {"files": [...]}, "F2": {"hold": "the question"}}`."""
    try:
        said = json.loads(raw.decode("utf-8-sig"))
    except ValueError:
        raise ValueError(T("pack.no_json")) from None
    if not isinstance(said, dict):
        raise ValueError(T("pack.no_json"))
    known = {c["id"] for c in found}
    strangers = [i for i in said if i not in known]
    if strangers:
        raise ValueError(T("pack.stranger", ids=", ".join(strangers)))
    missing = [c["id"] for c in found if not c["held"] and not _answered(said.get(c["id"]))]  # a question holds, files or not
    if missing:
        raise ValueError(T("pack.missing", ids=", ".join(missing)))
    return said


def _answered(a) -> bool:
    text = lambda v: isinstance(v, str) and bool(v.strip())
    if not isinstance(a, dict):
        return False
    files = a.get("files")
    return text(a.get("hold")) or isinstance(files, list) and bool(files) and all(map(text, files))


def _path(file: str) -> str:
    return posixpath.normpath(file.strip().replace("\\", "/")).lower()


def share(a: list[str], b: list[str]) -> list[str]:
    """The files both name; a folder holds everything under it."""
    under = lambda x, y: y == "." or x == y or x.startswith(y + "/")
    return [f for f in a if any(under(_path(f), _path(g)) or under(_path(g), _path(f)) for g in b)]


def cut(ids: list[str], deps: dict[str, set], touches: dict, held: dict) -> tuple[list[dict], dict]:
    """The blocks, each with the numbers of the ones it comes after; and what stays out, with why."""
    out, left = dict(held), []
    for i in ids:
        stuck = [d for d in ids if d in deps[i] and d in out]
        if i not in out and stuck:
            out[i] = stuck
        elif i not in out:
            left.append(i)
    tied = lambda i, j: i in deps[j] or j in deps[i] or bool(share(touches[i]["files"], touches[j]["files"]))
    blocks: list[dict] = []
    while left:
        block = [left.pop(0)]
        while len(block) < MOST:
            nxt = next((i for i in left if not deps[i] & set(left) and any(tied(i, j) for j in block)), None)
            if nxt is None:
                break
            left.remove(nxt)
            block.append(nxt)
        after = [n for n, b in enumerate(blocks, 1) if any(tied(i, j) for i in block for j in b["ids"])]
        blocks.append({"ids": block, "after": after})
    return blocks, out


def propose(found: list[dict], said: dict) -> tuple[list[dict], dict]:
    held = {c["id"]: c["held"] or T("pack.asks", what=said[c["id"]]["hold"].strip()) for c in found
            if c["held"] or said[c["id"]].get("hold")}
    return cut([c["id"] for c in found], {c["id"]: set(c["waits"]) for c in found}, said, held)


def _why(block: list[str], found: dict, said: dict) -> str:
    """What ties the block: the files two of its features name, and who waits for whom."""
    files = [f for i in block for j in block if i != j for f in share(said[i]["files"], said[j]["files"])]
    seen = list({_path(f): f for f in files}.values())
    waits = [T("pack.depends", id=i, on=", ".join(d for d in found[i]["waits"] if d in block))
             for i in block if set(found[i]["waits"]) & set(block)]
    same = [T("pack.same", files=", ".join(f"`{f}`" for f in seen[:3]) + ("…" if len(seen) > 3 else ""))] if seen else []
    return " · ".join(same + waits) or T("pack.alone")


def order(ids: list[str], flag: str) -> str:
    return f"/feature {ids[0] if len(ids) == 1 else '[' + ', '.join(ids) + ']'} --{flag}"


def pack_table(title: str, found: list[dict], said: dict, mean: float | None, form: str | None) -> list[str]:
    blocks, held = propose(found, said)
    named = {c["id"]: c for c in found}
    free = [b for b in blocks if not b["after"]][:AT_ONCE]
    together = order([i for b in free for i in b["ids"]], "subagents") if len(free) > 1 and form != "delegate" else None
    shown = free if form == "subagents" else blocks[:1] if form == "delegate" else blocks
    out = [T("pack.title", title=title), ""]
    if not blocks:
        out.append(T("pack.nothing"))
    out += [T("pack.columns"), "|:-:|---|---|:-:|--:|"]
    for n, b in enumerate(blocks, 1):
        if b in shown:
            cost = f"≈ {short(mean * len(b['ids']))}" if mean else "—"
            out.append(f"| **{n}** | {' → '.join(f'**{i}** ' + named[i]['name'] for i in b['ids'])} | {_why(b['ids'], named, said)} | "
                       f"{', '.join(map(str, b['after'])) or '–'} | {cost} |")
    out += [f"| ⏸️ | **{i}** {named[i]['name']} | {T('pack.waits', what=', '.join(w)) if isinstance(w, list) else _cell(w)} | | |"
            for i, w in held.items()]
    if form != "subagents" or not together:
        out += ["", *(f"{n}. `{order(b['ids'], 'delegate')}`" for n, b in enumerate(blocks, 1) if b in shown)]
    if together:
        out += ["", T("pack.at_once", which=", ".join(str(blocks.index(b) + 1) for b in free), run=together)]
    elif form == "subagents" and blocks:
        out += ["", T("pack.in_series")]
    return out


def _cell(text: str) -> str:
    return " ".join(text.replace("|", "\\|").split())
