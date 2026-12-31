"""The recipe of a project (F236, F238): how its kind of application is arranged, by the name its flow.md gives it. A recipe is a
text the skills read, in the skill of the canon: here is only which one it is, and whether Flow has it."""
from __future__ import annotations

import re
from pathlib import Path

from project.project import Project

FOLDER = Path(__file__).resolve().parents[3] / "canon" / "recipes"
NAMED = re.compile(r"\brecipe:[ \t`*\"]*([\w-]+)", re.IGNORECASE)


def known() -> list[str]:
    return sorted(f.stem for f in FOLDER.glob("*.md"))


def named(p: Project) -> str | None:
    """The one flow.md names (`recipe: web, size app`), `none` when it says that none fits; None when it says nothing."""
    path = p.cfg_path.parent / "flow.md"
    found = NAMED.search(path.read_text(encoding="utf-8", errors="replace")) if path.is_file() else None
    return found and found[1].lower()
