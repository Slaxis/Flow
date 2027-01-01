"""A project: its folder and its flow.json. What its plan says is of plan.py."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

from project.tables import tables
from project.workspace import WORKSPACE, Workspace
from sources.gitwatch import git
from sources.lang import FALLBACK, languages, written_in

DEFAULTS = {"roadmap": "docs/ROADMAP.md", "checklist": "docs/CHECKLIST.md", "version": "VERSION"}


class Project:
    def __init__(self, home: Path, cfg_path: Path, ws: Workspace | None = None):
        self.home, self.cfg_path = home, cfg_path
        self.cfg = c = json.loads(cfg_path.read_text(encoding="utf-8"))
        self.ws = ws if ws is not None else Workspace.find(home)
        self.name = self.ws.name_of(home) if self.ws else None
        self.root = (self.home / c.get("root", ".")).resolve()
        self.title = c.get("title", self.home.name)
        self.item = re.compile(r"^[%s]\d+[a-z]?$" % re.escape(c.get("ids", "FT")))
        self.hand = set(c.get("hand_proof", []))
        # "auto": bare /flow runs the steps itself until a stop that is the author's; with no field, manual
        # (decision 0009: the projects of before stay as they were; /flow init writes "auto" in a new one)
        self.mode = c.get("mode", "manual")
        self.branches = c.get("branches", {})
        self.integration = self.branches.get("integration")
        self.ship = c.get("ship", "pr" if self.integration else "direct")
        self.limits = {k: int(v) for k, v in c.get("limits", {"built": 5, "review": 3}).items()}
        self.provider = c.get("provider", "none")
        self.uses = c.get("uses", {})
        # the projects whose hand test is this library's own (F113), by their names in the workspace
        named = c.get("provers", [])
        self.provers = [n.lower() for n in named if isinstance(n, str)] if isinstance(named, list) else []

    @property
    def result_only(self) -> bool:
        """`explain: result`, of who never programmed (F255): no canon, no S̄ and no branch in what they read."""
        return self.cfg.get("explain") == "result"

    @property
    def language(self) -> str:
        """The language Flow prints in here (F47): `language` of flow.json; with none, the one the plan is written
        in, by the headers of its tables; with no plan to tell it by, English."""
        return self.language_from[0]

    @property
    def language_from(self) -> tuple[str, str]:
        """The language, and where it comes from: `kept` in flow.json, the `plan`, or the `default`."""
        named = self.cfg.get("language")
        if isinstance(named, str) and named in languages():
            return named, "kept"
        headers = {c for key in ("checklist", "roadmap") for header, _ in tables(self.read(key)) for c in header}
        found = written_in(headers)
        return (found, "plan") if found else (FALLBACK, "default")

    @classmethod
    def at(cls, folder: Path, ws: Workspace | None = None) -> "Project | None":
        cfg = folder / ".claude" / "flow.json"
        return cls(folder, cfg, ws) if cfg.is_file() else None

    @classmethod
    def named(cls, ws: Workspace, name: str) -> "Project | None":
        """The project a workspace calls by this name, when its folder has a flow.json."""
        path = next((v for n, v in ws.projects.items() if n.lower() == name.lower()), None)
        return cls.at(path, ws) if path else None

    @classmethod
    def find(cls, start: Path, name: str | None = None) -> "Project":
        """The project named, or the nearest one from `start` up, or the home of the workspace there."""
        if name:
            ws = Workspace.find(start)
            if ws is None:
                sys.exit(f"flow: --project {name} needs a .claude/{WORKSPACE} from here up")
            found = cls.named(ws, name)
            if found is None:
                sys.exit(f"flow: no project `{name}` with a flow.json in {ws.home} "
                         f"(the workspace names: {', '.join(ws.projects) or 'none'})")
            return found
        for folder in [start, *start.parents]:
            found = cls.at(folder)
            if found:
                return found
            if (folder / ".claude" / WORKSPACE).is_file():
                ws = Workspace.find(folder)
                home = cls.named(ws, ws.cfg["home"]) if ws.cfg.get("home") else None
                if home:
                    return home
                sys.exit(f"flow: {folder} is a workspace with no project of its own; go into one, or name it "
                         f"with --project ({', '.join(ws.projects) or 'none yet'}); --workspace lists them")
        sys.exit("flow: no .claude/flow.json from here up; /flow explains how to start one")

    def read(self, key: str, rev: str | None = None) -> str:
        rel = self.cfg.get(key, DEFAULTS.get(key, key))
        if rev is None:
            path = self.root / rel
            return path.read_text(encoding="utf-8") if path.is_file() else ""
        if not self.cfg.get("git"):
            sys.exit("flow: the docs of this project are not in git; use --save and --since FILE")
        out = git(self.root, "show", f"{rev}:{rel}")
        return out or ""
