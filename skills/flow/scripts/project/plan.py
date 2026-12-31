"""What a Flow project is: its folder and flow.json, the workspace around it, and its plan, read from the roadmap
and the checklist. Everything else of Flow depends on this file; it depends only on gitwatch.py and lang.py."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

from sources.gitwatch import git
from sources.lang import FALLBACK, languages, names, written_in

VERSION = re.compile(r"(\d+)\.(\d+)\.(\d+)")
VERSION_NAMED = re.compile(r"(?<!\d)(?<!\d\.)" + VERSION.pattern + r"(?!\.?\d)")  # not a piece of 0.2.0.1
PACK = re.compile(r"^P\d+$")
STATES = ["todo", "doing", "built", "review", "dev", "done"]

DEFAULTS = {"roadmap": "docs/ROADMAP.md", "checklist": "docs/CHECKLIST.md", "version": "VERSION"}
REQUEST = re.compile(r"^R\d+$")
ORIGIN = re.compile(r"(?<![\w-])([\w-]+):(R\d+)\b")
WORKSPACE = "flow-workspace.json"


# ---------------------------------------------------------------- the project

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

    def project(self, name: str) -> "Project | None":
        path = next((v for n, v in self.projects.items() if n.lower() == name.lower()), None)
        return Project.at(path, self) if path else None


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
    def find(cls, start: Path, name: str | None = None) -> "Project":
        """The project named, or the nearest one from `start` up, or the home of the workspace there."""
        if name:
            ws = Workspace.find(start)
            if ws is None:
                sys.exit(f"flow: --project {name} needs a .claude/{WORKSPACE} from here up")
            found = ws.project(name)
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
                home = ws.project(ws.cfg["home"]) if ws.cfg.get("home") else None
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


# ---------------------------------------------------------------- reading the plan

def cells(line: str) -> list[str]:
    return [p.strip() for p in re.split(r"(?<!\\)\|", line.strip())[1:-1]]


def tables(text: str) -> list[tuple[list[str], list[list[str]]]]:
    found, header, rows = [], None, []
    for line in text.splitlines() + [""]:
        if line.lstrip().startswith("|"):
            row = cells(line)
            if header is None:
                header = row
            elif row and all(c and set(c) <= set("-: ") for c in row):
                continue
            else:
                rows.append(row)
        elif header is not None:
            found.append((header, rows))
            header, rows = None, []
    return found


def version(text: str) -> tuple[int, int, int] | None:
    m = VERSION.search(text or "")
    return (int(m[1]), int(m[2]), int(m[3])) if m else None


def versions_in(text: str) -> set[tuple[int, int, int]]:
    """Every version a text of the author names, with a `v` or not, also at the end of a sentence (F61)."""
    return {tuple(map(int, m)) for m in VERSION_NAMED.findall(text or "")}


STARTS_WITH_VERSION = re.compile(r"\W*v?" + VERSION.pattern + r"(?!\.?\d)")


def versions_proved(proof: str) -> set[tuple[int, int, int]]:
    """The versions the proof of the hand-test item proves. Its entries are separated by `;`, each one
    `date · version · what was used · the author's words`: an entry proves the version it starts with, the one its
    first or second field opens with, not one its words mention (F77). So a `;` inside the words proves nothing: what
    follows it does not open with a version. A proof with no `·` at all is free text, read as a person writes it."""
    proof = proof or ""
    if "·" not in proof:
        return versions_in(proof)
    heads = (STARTS_WITH_VERSION.match(field) for entry in proof.split(";") for field in entry.split("·")[:2])
    return {tuple(map(int, m.groups())) for m in heads if m}


def project_version(text: str) -> str:
    for pattern in (r'config/version\s*=\s*"([^"]+)"', r'(?m)^version\s*=\s*"([^"]+)"', r'"version"\s*:\s*"([^"]+)"'):
        m = re.search(pattern, text)
        if m and version(m[1]):
            return ".".join(map(str, version(m[1])))
    v = version(text)
    return ".".join(map(str, v)) if v else "0.0.0"


def _order(i: str) -> tuple[str, int, str]:
    m = re.match(r"([A-Z]+)(\d+)(.*)", i)
    return (m[1], int(m[2]), m[3]) if m else (i, 0, "")


def state_column(header: list[str]) -> int | None:
    for name in names("headers", "state"):
        if name in header:
            return header.index(name)
    return None


def column(header: list[str], *names: str) -> int | None:
    return next((header.index(n) for n in names if n in header), None)


def _read_items(p: Project, header: list[str], rows: list[list[str]], road: dict) -> None:
    """The backlog: each item's words, the version that closed it, and the requests it adopted."""
    for r in rows:
        if not (r and p.item.match(r[0])):
            continue
        road["items"][r[0]] = r[1] if len(r) > 1 else ""
        if len(r) > 2 and version(r[-1]):
            road["closed_in"][r[0]] = ".".join(map(str, version(r[-1])))
        for asker, rid in ORIGIN.findall(" ".join(r[1:])):
            road["origins"][f"{asker}:{rid}".lower()] = r[0]


def _read_requests(p: Project, header: list[str], rows: list[list[str]], road: dict) -> None:
    """The requests this project made of others."""
    to, what = column(header, *names("headers", "to")), column(header, *names("headers", "request"))
    waits, st = column(header, *names("headers", "waits")), state_column(header)
    for r in rows:
        if r and REQUEST.match(r[0]) and len(r) > max(to, what):
            road["requests"].append({
                "id": r[0], "to": r[to].strip("` ").lower(), "text": r[what],
                "waits": r[waits] if waits is not None and len(r) > waits else "",
                "closed": st is not None and len(r) > st and r[st].strip("` *").lower() == "done"})


def _read_packs(p: Project, header: list[str], rows: list[list[str]], road: dict) -> None:
    fc = header.index("Features")
    rc = header.index("Release") if "Release" in header else None
    for r in rows:
        if r and PACK.match(r[0]):
            feats = [x.strip() for x in r[fc].split(",") if x.strip()] if len(r) > fc else []
            rel = r[rc] if rc is not None and len(r) > rc else ""
            road["packs"][r[0]] = {"name": r[1] if len(r) > 1 else "", "features": feats, "release": rel}


def _read_releases(p: Project, header: list[str], rows: list[list[str]], road: dict) -> None:
    for r in rows:
        if r and r[0]:
            ps = [x.strip() for x in r[1].split(",") if x.strip()] if len(r) > 1 else []
            road["releases"].append({"name": r[0], "packs": ps, "sees": r[2] if len(r) > 2 else ""})


def _read_track(p: Project, header: list[str], rows: list[list[str]], road: dict) -> None:
    """The order the author left the features in, and the pointer of the release on it (F105)."""
    if "track" in road:  # the first is the one: the pointer is written in it
        return
    for r in rows[:1]:
        ids = [x.strip("`* ") for x in (r[1] if len(r) > 1 else "").split(",")]
        road["track"] = {"pointer": r[0].strip("`* ").strip("—-"), "ids": [i for i in ids if i]}


# T25: each table of the roadmap has its reader, picked by its header; the first that matches reads it
READERS = [
    (lambda h: h[:2] == ["Id", "Item"], _read_items),
    (lambda h: h[:1] == ["Id"] and column(h, *names("headers", "to")) is not None
     and column(h, *names("headers", "request")) is not None, _read_requests),
    (lambda h: h[:2] == ["Id", "Pack"] and "Features" in h, _read_packs),
    (lambda h: h[:2] == ["Release", "Packs"], _read_releases),
    (lambda h: len(h) > 1 and h[0] in names("headers", "pointer") and h[1] in names("headers", "track"), _read_track),
]


def _read_roadmap(p: Project, rev: str | None) -> dict:
    road = {"items": {}, "closed_in": {}, "origins": {}, "requests": [], "packs": {}, "releases": []}
    for header, rows in tables(p.read("roadmap", rev)):
        reader = next((read for match, read in READERS if match(header)), None)
        if reader:
            reader(p, header, rows, road)
    return road


def _checklist_row(p: Project, r: list[str], col: int) -> tuple:
    """A row of the checklist: its state, name, dependencies, and the proof when it is a hand-test item."""
    s = r[col].strip("` *").lower()
    return (s if s in STATES else "todo",
            r[1] if len(r) > 1 and col > 1 else "",
            r[2] if len(r) > 2 and col > 2 else "",
            " ".join(r[col + 1:]) if r[0] in p.hand and len(r) > col + 1 else None)


def _read_checklist(p: Project, rev: str | None) -> tuple[dict, dict, dict, dict]:
    states, proofs, names, deps = {}, {}, {}, {}
    for header, rows in tables(p.read("checklist", rev)):
        col = state_column(header) if header and header[0] == "Id" else None
        if col is None:
            continue
        for r in rows:
            if r and p.item.match(r[0]) and len(r) > col:
                states[r[0]], names[r[0]], deps[r[0]], proof = _checklist_row(p, r, col)
                if proof is not None:
                    proofs[r[0]] = proof
    return states, proofs, names, deps


def checklist_states(p: Project) -> dict[str, str]:
    """The state of each row of the checklist, one the backlog does not have included."""
    return _read_checklist(p, None)[0]


def _open_packs(packs: dict, done: set) -> list[str]:
    return sorted((k for k, v in packs.items() if not v["features"] or any(f not in done for f in v["features"])),
                  key=lambda k: int(k[1:]))


def _open_releases(releases: list[dict], packs: dict, state: dict) -> list[dict]:
    out = []
    for r in releases:
        if version(r["name"].split(" ")[0]) or r["name"].lower() in {n.lower() for n in names("headers", "later")}:
            continue
        feats = [f for k in r["packs"] for f in packs.get(k, {}).get("features", [])]
        if feats:
            out.append({"name": r["name"], "features": len(feats), "ids": feats, "sees": r.get("sees", ""),
                        "packs": [(k, packs.get(k, {}).get("features", [])) for k in r["packs"]],
                        "dev": sum(1 for f in feats if state.get(f) in ("dev", "done")),
                        "done": sum(1 for f in feats if state.get(f) == "done")})
    return out


def _lists(p: Project, state: dict, packs: dict) -> dict:
    """The lists of the plan; the hand-test items are the author's test, never planned work."""
    done = {i for i, s in state.items() if s == "done"}
    work = [i for i in state if i not in done and i not in p.hand]
    in_packs = {f for k in packs.values() for f in k["features"]}
    return {
        "packs": _open_packs(packs, done),
        "features": sorted(work, key=_order),
        "done": sorted((i for i in done if i not in p.hand), key=_order),
        "doing": sorted((i for i, s in state.items() if s == "doing"), key=_order),
        "loose": sorted((i for i in work if i not in in_packs), key=_order),
        "unknown": sorted((f for f in in_packs if f not in state), key=_order),
    }


class Plan(dict):
    """The plan of a project as its roadmap and checklist write it, and the questions the commands ask of it.
    It is the dict that --save keeps and --json prints, so a plan saved and a plan read compare key by key."""

    def __init__(self, project: Project, content: dict):
        super().__init__(content)
        self.project = project

    @classmethod
    def load(cls, project: Project, rev: str | None = None) -> "Plan":
        """At a revision, or in the working tree."""
        road = _read_roadmap(project, rev)
        states, proofs, names, deps = _read_checklist(project, rev)
        state = {i: "done" if i in road["closed_in"] else states.get(i, "todo") for i in road["items"]}
        return cls(project, {
            "version": project_version(project.read("version", rev)),
            "state": dict(sorted(state.items(), key=lambda kv: _order(kv[0]))),
            **_lists(project, state, road["packs"]),
            "releases": _open_releases(road["releases"], road["packs"], state),
            "titles": road["items"],
            "closed_in": road["closed_in"],
            "origins": road["origins"],
            "requests": road["requests"],
            "hand_proofs": proofs,
            "names": names,
            "deps": deps,
            "all_packs": road["packs"],
            "listed": sorted(states, key=_order),
            **({"track": road["track"]} if "track" in road else {}),
        })

    def piles(self) -> dict[str, list[str]]:
        out = {s: [] for s in STATES}
        for i, s in self["state"].items():
            out[s].append(i)
        return out

    def planned(self, ids: list[str]) -> list[str]:
        """The ids that are planned work: the hand-test items are the author's test."""
        return [i for i in ids if i not in self.project.hand]

    def ready_releases(self) -> list[dict]:
        """The open releases whose features are all in dev and not all done: they wait for the hand test. A pack with
        no feature yet (an unfold underway) is work nobody built: its release is not ready (F70)."""
        return [r for r in self["releases"] if r["features"] and r["dev"] == r["features"] > r["done"]
                and not self.to_unfold(r)]

    @staticmethod
    def to_unfold(release: dict) -> list[str]:
        """The packs of a release that have no feature yet."""
        return [k for k, features in release.get("packs", []) if not features]

    def unfolding(self) -> tuple[str, list[str]] | None:
        """The release that only waits for a pack to be unfolded: everything it has is in dev."""
        for r in self["releases"]:
            if r["features"] and r["dev"] == r["features"] > r["done"] and self.to_unfold(r):
                return r["name"], self.to_unfold(r)
        return None

    def underway(self) -> list[str]:
        """What was started and not finished: `doing`, and with `ship: direct` also `built`, which no PR will carry
        to the integration branch (F70)."""
        pl = self.piles()
        return self.planned(pl["doing"] + ([] if self.project.ship == "pr" else pl["built"]))


def write_states(p: Project, changes: dict[str, str]) -> list[str]:
    path = p.root / p.cfg.get("checklist", DEFAULTS["checklist"])
    lines = path.read_text(encoding="utf-8").splitlines() if path.is_file() else []
    col, missing, left = None, [], dict(changes)
    for k, line in enumerate(lines):
        if not line.lstrip().startswith("|"):
            col = None
            continue
        row = cells(line)
        if row and row[0] == "Id":
            col = state_column(row)
            continue
        if col is not None and row and row[0] in left and len(row) > col:
            parts = re.split(r"(?<!\\)\|", line)  # only the cell of the state is rewritten: a row with no closing
            parts[col + 1] = f" {left.pop(row[0])} "  # bar keeps its last cell, where the proof is (F71)
            lines[k] = "|".join(parts)
    missing = sorted(left, key=_order)
    if len(left) < len(changes):
        path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return missing
