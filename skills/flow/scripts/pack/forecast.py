"""What the plan does not say of a cut (F231): the files each feature should touch, the ones only the session can build, and the
pipelines of each release. A forecast, made before building: it stays on this machine, and without it a pack still runs."""
from __future__ import annotations

import json

from pack.proposal import FOLDER
from project.releases import folded
from sources.lines import hide

FILE = f"{FOLDER}/cuts.json"


def _read(p) -> dict:
    try:
        kept = json.loads((p.home / FILE).read_text(encoding="utf-8"))
        return {name: cut for name, cut in kept.items() if isinstance(cut, dict)}
    except (OSError, ValueError, AttributeError):  # no file, or one that nobody can read
        return {}


def of(p, release: str) -> dict:
    """The forecast of a release: with none, or a damaged one, everything is blank."""
    cut = _read(p).get(folded(release), {})
    files, alone, lines = cut.get("files"), cut.get("alone"), cut.get("pipelines")
    try:
        steps = {line["id"]: [[str(k) for k in step] for step in line["steps"]] for line in lines or []}
    except (KeyError, TypeError):
        steps = {}
    return {"files": files if isinstance(files, dict) and all(isinstance(f, list) for f in files.values()) else {},
            "alone": alone if isinstance(alone, list) else [], "one_writer": cut.get("one_writer") is True,
            "pipelines": steps, "follows": cut.get("follows")}


def keep(p, release: str, **said) -> None:
    kept = _read(p)
    kept[folded(release)] = {**kept.get(folded(release), {}), **said}
    hide(p.home / FOLDER)
    (p.home / FILE).write_text(json.dumps(kept, ensure_ascii=False, indent=1), encoding="utf-8")
