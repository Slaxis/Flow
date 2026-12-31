"""The proposal of `/pack` while it waits for the author (F231): it stays on this machine, in a folder that ignores itself, and
each proposal writes over the one before. Nothing of it is in the plan until the yes, which `cut.py` writes."""
from __future__ import annotations

import json

from project.releases import folded
from sources.lang import T
from sources.lines import hide

FOLDER = ".claude/flow-packs"
FILE = f"{FOLDER}/last.json"
BLOCK = {"id": str, "ids": list, "name": str, "kept": bool, "alone": bool}


def keep(p, release: str, sees: str, blocks: list[dict], said: dict, one_writer: bool, lines: dict[str, list[list[dict]]]) -> None:
    """The packs as the screen shows them, with the files each feature touches and the pipelines, for the commands that come after."""
    cut = {"release": release, "sees": sees, "one_writer": one_writer, "blocks": blocks,
           "files": {i: a["files"] for i, a in said.items() if a["files"]}, "alone": [i for i, a in said.items() if a["alone"]],
           "pipelines": [{"id": letter, "steps": [[b["id"] for b in step] for step in steps]} for letter, steps in lines.items()]}
    hide(p.home / FOLDER)
    (p.home / FILE).write_text(json.dumps(cut, ensure_ascii=False, indent=1), encoding="utf-8")


def _last(p) -> dict:
    try:
        kept = json.loads((p.home / FILE).read_text(encoding="utf-8"))
        return kept if isinstance(kept, dict) else {}
    except (OSError, ValueError):  # no file, or one that nobody can read
        return {}


def waiting(p) -> dict:
    """The proposal that waits for the yes; refused when there is none, or nobody can read it."""
    kept = _last(p)
    try:
        well = all(isinstance(b[k], t) for b in kept["blocks"] for k, t in BLOCK.items()) and isinstance(kept["release"], str)
    except (KeyError, TypeError):
        well = False
    if not well or not kept["blocks"]:
        raise ValueError(T("pack.none_kept"))
    return kept


def drop(p) -> None:
    (p.home / FILE).unlink(missing_ok=True)


def drop_old(p) -> None:
    """The table of the plan was shown, with each id beside its name: the numbers of a proposal of before mean nothing more."""
    if "packs" in _last(p):
        drop(p)


def other_meaning(p, now, asked: list[str]) -> str | None:
    """An id that a proposal showed and that is not that pack in the plan: one still waiting for the yes, or a number of a
    proposal of before the packs were of the plan. What the author read is said by its name, and never runs as another."""
    kept = _last(p)
    shown = kept.get("blocks") or kept.get("packs") or []
    for b in shown if isinstance(shown, list) else []:
        if not isinstance(b, dict) or not isinstance(b.get("ids"), list):
            continue
        k, was = b.get("id") or f"P{b.get('n')}", str(b.get("name") or "")
        mine = now["all_packs"].get(k)
        if k not in asked or mine and (set(b["ids"]) == set(mine["features"]) or b.get("kept") is True and set(b["ids"]) <= set(mine["features"])):
            continue  # one the proposal kept is of the plan already, and shows what is left of it
        if not mine:
            return T("pack.not_yet", id=k, name=was) if "release" in kept else T("pack.old", id=k, was=was)
        if folded(was) != folded(mine["name"]):
            return T("pack.other", id=k, was=was, now=mine["name"])
    return None
