"""The folder above several projects. It knows their names and folders, never what is in them."""
from __future__ import annotations

import json
from pathlib import Path

WORKSPACE = "flow-workspace.json"


class Workspace:
    """The folder above several projects, and the names they call each other by."""

    def __init__(self, folder: Path, cfg: dict):
        self.home, self.cfg = folder, cfg
        self.title = cfg.get("title", folder.name)
        self.projects = {name: (folder / path).resolve() for name, path in cfg.get("projects", {}).items()}

    @classmethod
    def find(cls, start: Path) -> "Workspace | None":
        for folder in [start, *start.parents]:
            cfg = folder / ".claude" / WORKSPACE
            if cfg.is_file():
                return cls(folder, json.loads(cfg.read_text(encoding="utf-8")))
        return None

    def name_of(self, home: Path) -> str | None:
        return next((n for n, path in self.projects.items() if path == home.resolve()), None)
