"""Where a Flow project stands, read from its plan files and from git: the size of the plan, the piles
of the states, the open releases, the next skill to run, and the ledger. No model tokens are spent here.

    python flow.py                      the header, the piles and the open releases
    python flow.py --save S.json        ... and keep the numbers in S.json
    python flow.py --since S.json       ... with what changed since S.json (or git:REV, docs in git)
    python flow.py --top 10             the bar of a priority list of 10
    python flow.py --next               the one skill to run next
    python flow.py --auto [--go] [--flags subagents,verify]   the next step of the automatic /flow, as JSON
    python flow.py --brief RELEASE|P1,P2   the plan of a release or of packs before they are built
    python flow.py --sync [--fix]       compare the states with git and the provider; --fix writes them
    python flow.py --ledger REV --ids A1,A2 [--model M] [--tests P/F/S] [--kind feature|release]
                                        append one line for a closed batch, counted from REV to HEAD; a
                                        batch also prints its canon block, against the last release's
    python flow.py --canon RELEASE      measure the canon when a release is composed: one `kind: canon` line in
                                        the ledger, and what changed since the canon of the release before
    python flow.py --remedy             after a release's canon, the remedy that runs: the measure 🔴, or 🟡 and
                                        worse, that pulls the score most; tests first when their reach is 🔴
    python flow.py --quadrant           the last 3 releases in the quadrant: the score, S̄, ρ, and the reserve
                                        or the brake when they fell in the debt
    python flow.py --json               everything, as JSON
    python flow.py --preset NAME        a flow.json to start from: indie, client, team or corporate
    python flow.py --workspace          one row per project of the workspace
    python flow.py --inbox              what the other projects of the workspace ask of this one
    python flow.py --requests           what this project asked of the others, and where each stands
    python flow.py --project NAME ...   any call above, on a project of the workspace by its name

The project is the nearest folder, from the current one up, with `.claude/flow.json`:

    {
      "title": "🎷 Game B",           the name in the header
      "root": ".",                              where the docs live, from the folder of .claude/
      "roadmap": "docs/ROADMAP.md",
      "checklist": "docs/CHECKLIST.md",
      "version": "project.godot",               a file with the version (from root)
      "ids": "MCT",                             the letters of the features
      "hand_proof": ["T1"],                     the author's hand test: in no pack
      "git": true,                              whether root is a git repo the docs are committed in
      "ship": "pr",                             "pr" (feature → PR → integration) or "direct"
      "branches": {"integration": "dev", "stable": "main", "feature": "feature/"},
      "limits": {"built": 5, "review": 3},
      "size": {"ok": 1000, "max": 1500},       optional: the lines a feature may change; none in indie
      "provider": "github",                     "github" (through gh) or "none"
      "review": 0,                              approvals of someone else a PR needs before its merge
      "tracker": "none",                        "none", "github" or "jira": who owns releases and packs
      "origin": "harvested",                    the origin a new release takes: "harvested" or "planned"
      "uses": {"engine": "addons/engine"},      checkouts of other projects (from the folder of .claude/):
                                                read-only here, changed only through a request
      "ledger": ".claude/flow-ledger.jsonl"
    }

`ship`, `provider`, `review`, `tracker`, `origin` and `size` are what a preset fills (--preset), and
`preset` keeps its name: the header shows each field that differs from it, and a value Flow cannot read.
The presets: `indie` (alone,
commits straight to the integration branch), `client` (alone, a client's scope, PRs), `team` (PRs
reviewed by a peer) and `corporate` (PRs, a review, a tracker that owns the releases).

The plan. A feature is a row of a table `| Id | Item | ... |` of the roadmap; its last column holds a
version when its release closed. A pack is a row of `| Id | Pack | Features | Release |`. A release is a
row of `| Release | Packs | ... |`; a name that starts with x.y.z is closed. A feature's state is the
column `Estado` (or `State`) of a table of the checklist:

    todo → doing → built → review → dev → done

`done` also holds for a feature whose release has a version. With no `branches.integration`, a project
skips `review` and `dev`, and a feature closes as `done`. Observed truth wins: --sync
reads the branches (merged into the integration branch → `dev`) and, with the provider, the open PRs
(→ `review`); it never moves a state backwards.

The workspace. A folder above several projects may hold `.claude/flow-workspace.json`:

    {
      "title": "🎮 Arcade",
      "home": "engine",                         the project a session opened in this folder works on
      "projects": {"engine": "engine", "game-a": "own/GameA"}      name: folder of its .claude/
    }

A project asks another one for a change with a row of `| Id | Para | Pedido | Espera | Estado |` (or
`| Id | To | Request | Waits | State |`) in its own roadmap: `R1`, the name of the project asked, the
author's words, the features that wait for it. The project asked adopts it by writing `<asker>:R1` in the
row of the item it becomes. Nobody writes in the files of another project: where a request stands is
read from both plans (asked → adopted → delivered) and, with `uses`, from the tag `v<version>` in the
asker's checkout (→ in use). The asker closes the row with `done` in its state.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

from gitwatch import git, observe
from scoreboard import (canon, canon_delta, debt_streak, hand_test, ledger, ledger_lines, notes_line, parse_fates,
                        quadrant_table, quadrants, remedy, remedy_line, satisfaction, satisfaction_line)

HERE = Path(__file__).resolve().parent
VERSION = re.compile(r"(\d+)\.(\d+)\.(\d+)")
PACK = re.compile(r"^P\d+$")
STATES = ["todo", "doing", "built", "review", "dev", "done"]
ICON = {"todo": "📋", "doing": "🔨", "built": "📦", "review": "👀", "dev": "🧪", "done": "✅"}

DEFAULTS = {"roadmap": "docs/ROADMAP.md", "checklist": "docs/CHECKLIST.md", "version": "VERSION"}
REQUEST = re.compile(r"^R\d+$")
ORIGIN = re.compile(r"(?<![\w-])([\w-]+):(R\d+)\b")
WORKSPACE = "flow-workspace.json"

# What differs between the ways of working. A preset only fills these fields of flow.json; a project
# changes any of them afterwards.
PRESETS = {
    "indie": {"ship": "direct", "provider": "none", "review": 0, "tracker": "none", "origin": "harvested"},
    # A size caps a feature only where someone imposes a PR size: alone, a feature is cut by the idea.
    "client": {"ship": "pr", "provider": "github", "review": 0, "tracker": "none", "origin": "planned",
               "size": {"ok": 1000, "max": 1500}},
    "team": {"ship": "pr", "provider": "github", "review": 1, "tracker": "none", "origin": "harvested",
             "size": {"ok": 1000, "max": 1500}},
    "corporate": {"ship": "pr", "provider": "github", "review": 1, "tracker": "jira", "origin": "planned",
                  "size": {"ok": 1000, "max": 1500}},
}


# The values each field of a preset may take; anything else is read by no part of Flow.
ALLOWED = {"ship": ("pr", "direct"), "provider": ("github", "none"), "tracker": ("none", "github", "jira"),
           "origin": ("harvested", "planned"), "mode": ("manual", "semi", "auto"), "explain": ("short", "plain")}


def preset_drift(p: "Project") -> list[str]:
    """What flow.json says against the preset it declares: a value Flow cannot read is wrong; a field that
    differs is the project's own choice, shown so it is a choice and not a leftover."""
    name = p.cfg.get("preset")
    if not name:
        return []
    if name not in PRESETS:
        return [f"{WRONG} preset `{name}` não existe (há {', '.join(PRESETS)})"]
    out, differs, wrong = [], [], set()
    for key, allowed in ALLOWED.items():
        value = p.cfg.get(key)
        if value is not None and value not in allowed:
            wrong.add(key)
            out.append(f"{WRONG} `{key}: {value}` não é um valor do Flow ({' ou '.join(allowed)})")
    review = p.cfg.get("review")
    if review is not None and not (isinstance(review, int) and review >= 0):
        out.append(f"{WRONG} `review: {review}` deveria ser um número de aprovações, 0 ou mais")
    expected = PRESETS[name]
    for key in ("ship", "provider", "review", "tracker", "origin", "size"):
        if key in p.cfg and key not in wrong and p.cfg[key] != expected.get(key):
            want = json.dumps(expected[key], ensure_ascii=False) if key in expected else "nenhum"
            differs.append(f"`{key}` (o preset diz {want})")
    if differs:
        out.append(f"{STILL} difere do preset `{name}`: {', '.join(differs)}")
    return out


def preset(name: str) -> dict:
    return {"title": "", "preset": name, "root": ".", "roadmap": DEFAULTS["roadmap"],
            "checklist": DEFAULTS["checklist"], "version": DEFAULTS["version"], "ids": "FT",
            "hand_proof": ["T1"], "git": True, **PRESETS[name],
            "branches": {"integration": "dev", "stable": "main", "feature": "feature/"},
            "limits": {"built": 5, "review": 3}, "uses": {},
            "ledger": ".claude/flow-ledger.jsonl"}
CLOSES, GROWS, WRONG, STILL = "🟢", "🟡", "🔴", "⚪"
BAR, TOP_W = 10, 36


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
    for name in ("Estado", "State"):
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
    to, what = column(header, "Para", "To"), column(header, "Pedido", "Request")
    waits, st = column(header, "Espera", "Waits"), state_column(header)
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


# T25: each table of the roadmap has its reader, picked by its header; the first that matches reads it
READERS = [
    (lambda h: h[:2] == ["Id", "Item"], _read_items),
    (lambda h: h[:1] == ["Id"] and column(h, "Para", "To") is not None and column(h, "Pedido", "Request") is not None,
     _read_requests),
    (lambda h: h[:2] == ["Id", "Pack"] and "Features" in h, _read_packs),
    (lambda h: h[:2] == ["Release", "Packs"], _read_releases),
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


def _open_packs(packs: dict, done: set) -> list[str]:
    return sorted((k for k, v in packs.items() if not v["features"] or any(f not in done for f in v["features"])),
                  key=lambda k: int(k[1:]))


def _open_releases(releases: list[dict], packs: dict, state: dict) -> list[dict]:
    out = []
    for r in releases:
        if version(r["name"].split(" ")[0]) or r["name"].lower() in ("later", "depois da 1.0"):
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


def plan(p: Project, rev: str | None = None) -> dict:
    """The plan as the roadmap and the checklist write it, at a revision or in the working tree."""
    road = _read_roadmap(p, rev)
    states, proofs, names, deps = _read_checklist(p, rev)
    state = {i: "done" if i in road["closed_in"] else states.get(i, "todo") for i in road["items"]}
    return {
        "version": project_version(p.read("version", rev)),
        "state": dict(sorted(state.items(), key=lambda kv: _order(kv[0]))),
        **_lists(p, state, road["packs"]),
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
    }


def piles(now: dict) -> dict[str, list[str]]:
    out = {s: [] for s in STATES}
    for i, s in now["state"].items():
        out[s].append(i)
    return out


# ---------------------------------------------------------------- requests between projects

ASKED, ADOPTED, DELIVERED, IN_USE, LOST = "asked", "adopted", "delivered", "in use", "unknown"
REQ_ICON = {ASKED: "🆕", ADOPTED: "🔨", DELIVERED: "📬", IN_USE: "✅", LOST: "🔴"}


def why_missing(ws: Workspace, name: str) -> str:
    """Why a project asked has no plan to read (F45): the workspace does not name it, its folder does not
    exist, or the folder has no Flow yet."""
    path = next((v for n, v in ws.projects.items() if n.lower() == name.lower()), None)
    if path is None:
        return f"`{name}` não é um projeto do workspace"
    if not path.is_dir():
        return f"a pasta de `{name}` não existe"
    return f"`{name}` ainda não tem Flow: `/flow init` lá"


def request_status(asker: Project, req: dict, cache: dict | None = None) -> dict:
    """Where a request stands, read from the plan of the project asked and from the asker's checkout."""
    out = {**req, "from": asker.name, "key": f"{asker.name}:{req['id']}", "status": LOST, "note": ""}
    target = asker.ws.project(req["to"]) if asker.ws and asker.name else None
    if target is None:
        out["note"] = why_missing(asker.ws, req["to"]) if asker.ws and asker.name else "este projeto não está num workspace"
        return out
    cache = cache if cache is not None else {}
    theirs = cache.get(target.home) or cache.setdefault(target.home, plan(target))
    item = theirs["origins"].get(out["key"].lower())
    if item is None:
        out.update(status=ASKED, note="sem adotar")
        return out
    state = theirs["state"].get(item, "todo")
    out["item"] = item
    if state != "done":
        out.update(status=ADOPTED, note=f"{item} ({state})")
        return out
    ver = theirs["closed_in"].get(item)
    out.update(status=DELIVERED, version=ver, note=f"{item}, v{ver}" if ver else item)
    path = asker.uses.get(req["to"]) or next((v for k, v in asker.uses.items() if k.lower() == req["to"]), None)
    if ver and path:
        checkout = asker.home / path
        if git(checkout, "merge-base", "--is-ancestor", f"v{ver}", "HEAD") is not None:
            out.update(status=IN_USE, note=f"{item}, v{ver}: já está em `{path}`; feche o pedido com `done`")
        else:
            out["note"] = f"{item}, v{ver}: atualize `{path}`"
    return out


def own_requests(p: Project, now: dict) -> list[dict]:
    cache: dict = {}
    return [request_status(p, r, cache) for r in now["requests"] if not r["closed"]]


def inbox(p: Project) -> list[dict]:
    """The open requests the other projects of the workspace make of this one."""
    if not p.ws or not p.name:
        return []
    out, cache = [], {}
    for name in p.ws.projects:
        other = p.ws.project(name)
        if other is None or other.home == p.home:
            continue
        theirs = cache.get(other.home) or cache.setdefault(other.home, plan(other))
        for r in theirs["requests"]:
            if not r["closed"] and r["to"] == p.name.lower():
                out.append({**request_status(other, r, cache), "title": other.title})
    return out


def request_table(rows: list[dict], who: str) -> list[str]:
    head = "De" if who == "from" else "Para"
    out = [f"| Pedido | {head} | O quê | Espera | Onde está |", "|---|---|---|---|---|"]
    for r in rows:
        name = r.get("title", r["from"]) if who == "from" else r["to"]
        key = r["key"] if who == "from" else r["id"]
        out.append(f"| {key} | {name} | {r['text']} | {r['waits']} | {REQ_ICON[r['status']]} {r['note']} |")
    return out


def workspace_table(ws: Workspace) -> list[str]:
    out = [f"### {ws.title}", "",
           "| Projeto | | Versão | 📋 | 🔨 | 📦 | 👀 | 🧪 | 📨 | ⚠️ | Próximo |",
           "|---|---|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|---|"]
    reds = []
    for name, path in ws.projects.items():
        p = Project.at(path, ws)
        if p is None:
            where = "pasta não existe" if not path.is_dir() else "sem Flow: `/flow init` lá"
            out.append(f"| {name} | | | | | | | | | | {where} |")
            continue
        warn = warnings(p)
        reds += [f"- {WRONG} {name}: {w.removeprefix(WRONG).strip()}" for w in warn if w.startswith(WRONG)]
        count = " ".join(f"{mark}{n}" for mark in (WRONG, STILL) if (n := sum(w.startswith(mark) for w in warn)))
        now = plan(p)
        pl = piles(now)
        new = sum(1 for r in inbox(p) if r["status"] == ASKED)
        nxt = next_line(p, now, short=True)
        out.append(f"| {name} | {p.title} | {now['version']} | " + " | ".join(str(len(pl[k])) for k in STATES[:5])
                   + f" | {new or ''} | {count} | {nxt} |")
    return out + ([""] + reds if reds else [])


# ---------------------------------------------------------------- printing

def _delta(now: dict, before: dict | None, key: str, up: str = GROWS, down: str = CLOSES) -> str:
    if before is None or key not in before:
        return ""
    d = len(now[key]) - len(before[key])
    return f" {up}▲{d}" if d > 0 else f" {down}▼{-d}" if d < 0 else ""


def _bar(done: int, total: int, width: int = BAR) -> str:
    share = done / total if total else 0.0
    full = round(share * width)
    return f"{'█' * full}{'░' * (width - full)} {round(share * 100)}%"


def light(n: int, limit: int | None) -> str:
    if not limit:
        return ""
    return " 🔴" if n > limit else " 🟡" if n == limit else ""


def header(p: Project, now: dict, before: dict | None = None) -> list[str]:
    done, planned = len(now["done"]), len(now["features"])
    row = [f"{len(now['packs'])}{_delta(now, before, 'packs')}",
           f"{planned}{_delta(now, before, 'features')}",
           f"{done}{_delta(now, before, 'done', up=CLOSES, down=WRONG)}",
           _bar(done, done + planned)]
    out = [f"### {p.title} · v{now['version']}", "",
           "| packs | features planejadas | feitas | plano feito |", "|:-:|:-:|:-:|:--|",
           "| " + " | ".join(row) + " |", ""]
    pl = piles(now)
    shown = [s for s in STATES if s not in ("todo", "done")]
    if not p.integration:
        shown = [s for s in shown if pl[s]]
    parts = [f"{ICON['todo']} {len(pl['todo'])} todo"]
    parts += [f"{ICON[s]} {len(pl[s])} {s}{light(len(pl[s]), p.limits.get(s))}" for s in shown]
    out.append(" · ".join(parts))
    for r in now["releases"]:
        out.append(f"🚀 **{r['name']}** · {r['done']}/{r['features']} feitas"
                   + (f", {r['dev']} em dev" if p.integration else "") + f" · {_bar(r['done'], r['features'], 8)}")
    sat = satisfaction_line(satisfaction(p))
    if sat:
        out.append(sat)
    return out


def details(now: dict, before: dict | None) -> list[str]:
    out = []
    if before is not None:
        was = set(before["features"]) | set(before["done"])
        now_all = set(now["features"]) | set(now["done"])
        for color, label, ids in (
            (GROWS, "entraram", [i for i in now["features"] if i not in was]),
            (CLOSES, "feitas agora", [i for i in now["done"] if i not in set(before["done"])]),
            (CLOSES, "saíram sem fazer", [i for i in before["features"] if i not in now_all]),
            (WRONG, "reabertas", [i for i in now["features"] if i in set(before["done"])]),
            (GROWS, "packs novos", [k for k in now["packs"] if k not in set(before["packs"])]),
            (CLOSES, "packs fechados ou cortados", [k for k in before["packs"] if k not in set(now["packs"])]),
        ):
            if ids:
                out.append(f"- {color} {label}: {', '.join(sorted(ids, key=_order))}")
        moved = [f"{i} {before.get('state', {}).get(i, '?')}→{s}" for i, s in now["state"].items()
                 if i in before.get("state", {}) and before["state"][i] != s and s != "done"]
        if moved:
            out.append(f"- {STILL} andaram: {', '.join(moved)}")
    if now["doing"]:
        out.append(f"- {STILL} em andamento: {', '.join(now['doing'])}")
    if now["loose"]:
        out.append(f"- {WRONG} fora de pack: {', '.join(now['loose'])}")
    if now["unknown"]:
        out.append(f"- {WRONG} num pack, sem item no Backlog: {', '.join(now['unknown'])}")
    return out


def request_lines(p: Project, now: dict) -> list[str]:
    out = []
    new = [r["key"] for r in inbox(p) if r["status"] == ASKED]
    if new:
        out.append(f"- 📨 pedidos de outros projetos sem adotar: {', '.join(new)}")
    for r in own_requests(p, now):
        if r["status"] in (DELIVERED, IN_USE, LOST):
            out.append(f"- {REQ_ICON[r['status']]} {r['id']} → {r['to']}: {r['note']}")
    return out


def top(now: dict, n: int) -> str:
    done, planned = len(now["done"]), len(now["features"])
    total = done + planned
    n = min(n, planned)
    if not total:
        return "[" + "░" * TOP_W + "]\nnada planejado"
    d = round(done / total * TOP_W)
    t = max(1, round(n / total * TOP_W)) if n else 0
    return f"[{'█' * d}{'▓' * t}{'░' * max(0, TOP_W - d - t)}]\n{done} feitas · +{n} com esta lista · faltam {planned - n}"


def _dev_hint(p: Project, now: dict, pl: dict, doing: list[str], todo: list[str]) -> tuple[str | None, str]:
    """What the features in dev ask for: the next step itself, or a note for the step that comes.
    The author tests releases, not batches (decision 0008): features in dev do not stop the work. The hand
    test comes first only when a composed release waits only for it (G4); with nothing left to build, the
    next step is to compose the release."""
    if not pl["dev"]:
        return None, ""
    ready = [r["name"] for r in ready_releases(now)]
    if ready:
        return (f"👉 teste a build de `{p.integration or 'dev'}` e mande `/test-notes`, depois `/release --close`"
                f" · fecha {', '.join(ready)}."), ""
    if not doing and not todo:
        return f"👉 `/feature --release` · {len(pl['dev'])} em dev: monta o release e pede o teste na mão.", ""
    return None, f" · 🧪 {len(pl['dev'])} em dev; `/feature --release` quando quiser testar"


def _publish_hint(p: Project, pl: dict) -> str | None:
    if pl["review"]:
        return f"👉 `/pr` · {len(pl['review'])} PR aberto ({', '.join(pl['review'][:5])}): ler votos e comentários."
    if pl["built"] and p.ship == "pr":
        return f"👉 `/pr` · {len(pl['built'])} construída sem PR ({', '.join(pl['built'][:5])})."
    return None


def _work_hint(p: Project, pl: dict, doing: list[str], todo: list[str], waiting: str) -> str:
    if doing:
        return f"👉 `/feature [{', '.join(doing)}]` · em andamento{waiting}."
    if not waiting and any(i in p.hand for i in pl["doing"]):
        return f"👉 teste a versão e mande `/test-notes` · o teste na mão ({', '.join(sorted(p.hand))}) está aberto."
    if p.limits.get("built") and len(pl["built"]) >= p.limits["built"]:
        return "👉 entregue antes de construir mais: a pilha `built` está cheia."
    new = [r["key"] for r in inbox(p) if r["status"] == ASKED]
    if new:
        return f"👉 `/roadmap` · {len(new)} pedido de outro projeto sem adotar ({', '.join(new[:5])}){waiting}."
    if todo:
        return f"👉 `/feature` · a próxima da lista (ou `/checklist` para escolher){waiting}."
    return "👉 `/roadmap` · o plano está vazio: hora de planejar."


def suggest(p: Project, now: dict) -> str:
    """The next skill, by the flow's priority: finish before starting. First what waits to be published,
    then what the features in dev ask for, then the work."""
    pl = piles(now)
    publish = _publish_hint(p, pl)
    if publish:
        return publish
    doing, todo = planned(p, pl["doing"]), planned(p, pl["todo"])
    step, waiting = _dev_hint(p, now, pl, doing, todo)
    return step or _work_hint(p, pl, doing, todo, waiting)


def hand_tests(p: Project, version: str) -> list[dict]:
    return [l for l in ledger_lines(p) if l.get("kind") == "notes" and l.get("version") == version]


def tested(p: Project, now: dict) -> bool:
    """The author's hand test of the version dev is at is recorded: its notes line in the ledger (F20), or
    the version named in the proof of the hand-test item."""
    v = now["version"]
    if hand_tests(p, v):
        return True
    word = re.compile(rf"(?<![\d.]){re.escape(v)}(?![\d.])")
    return any(word.search(t) for t in now.get("hand_proofs", {}).values())


def approved(p: Project, now: dict) -> bool:
    """The hand test approves the version (F27): its last notes line has an approval and asks for nothing.
    A proof written before the notes lines existed (F20) still counts as it did."""
    lines = hand_tests(p, now["version"])
    if lines:
        return lines[-1].get("approve", 0) > 0 and lines[-1].get("demand", 0) == 0
    return tested(p, now)


# Why each stop of the automatic /flow exists, in everyday words, for a project with `explain: plain` (F17).
EXPLAIN = {
    "test": "Paro aqui porque só você sabe se ficou bom: os testes automáticos conferem o código, não se é o "
            "que você queria.",
    "retest": "Paro porque o seu teste pediu mudanças e o plano não tem mais nada: só um teste novo diz o que "
              "ainda falta.",
    "plan": "Paro para você ver o plano antes: mudar de ideia agora custa uma frase; depois de construído, custa "
            "uma volta inteira.",
    "publish": "Paro porque publicar (mandar ao GitHub, criar a versão) sai no seu nome: só você decide quando.",
    "empty": "Paro porque o plano está vazio: o Flow não inventa o que construir, as ideias são suas.",
}


# The cycle of the cheat sheet, and the place of each kind of step in it: with `explain: plain`, every step
# says where the author is, so the first project teaches the cycle by going round it (F18).
CYCLE = ["📥 pedido", "🔨 faz", "👀 revisa", "🧪 você testa", "📤 pronto"]
PLACE = {"empty": 0, "ask": 0, "plan": 0, "build": 1, "publish": 2, "test": 3, "retest": 3}
PLACE_CLOSE = 4


def where(kind: str, run: "str | None") -> str:
    at = PLACE_CLOSE if run == "/release --close" else PLACE[kind]
    path = " → ".join(f"**{c}**" if i == at else c for i, c in enumerate(CYCLE))
    return f"📍 passo {at + 1} de {len(CYCLE)}: {path}"


# The flags the author may type with /flow for the builds of its loop (F26); publishing stays out.
PASS_FLAGS = ("--subagents", "--verify")


def auto_step(p: Project, now: dict, go: bool = False, flags: tuple = ()) -> dict:
    """The next step of the automatic /flow (decision 0009): the command it runs, and whether it stops
    there because what comes next is the author's (the hand test, publishing, the ideas). `brief` names
    what a build is about to start (a release, or the pack of the first priority): `auto` shows its plan
    and goes on, `semi` stops for the author's yes (`go`) first (F24, F25)."""
    st = _auto_step(p, now)
    if st["run"] and st["run"].startswith("/feature"):
        st["run"] += "".join(f" {f}" for f in PASS_FLAGS if f in flags)
    st["ignored"] = [f for f in flags if f not in PASS_FLAGS]
    if p.mode == "semi" and st["brief"] and not go:
        st.update(then=st["run"], run=None, stop=True, kind="plan",
                  why="o plano antes de construir: `/flow yes` constrói, `/flow <o que mudar>` ajusta o plano")
    if p.cfg.get("explain") == "plain":
        st["where"] = where(st["kind"], st["run"])
        if st["stop"]:
            st["explain"] = EXPLAIN[st["kind"]]
    return st


def next_line(p: Project, now: dict, short: bool = False) -> str:
    """What `--next` says (the automatic step in `auto` and `semi`, the skill to run in `manual`); `short`,
    for the workspace's column (F44): up to the first explanation, the colon or the ` · `."""
    if p.mode in ("auto", "semi"):
        st = auto_step(p, now)
        line = f"👉 `/flow` · vai rodar `{st['run']}`: {st['why']}." if st["run"] else f"👉 {st['why']}."
        return line.removeprefix("👉 ").split(":")[0].rstrip(".") if short else line
    line = suggest(p, now)
    return line.removeprefix("👉 ").split(" · ")[0] if short else line


def _step(run, stop, why, ids=None, brief=None, kind=None) -> dict:
    return {"run": run, "stop": stop, "why": why, "ids": ids, "brief": brief, "kind": kind}


def planned(p: Project, ids: list[str]) -> list[str]:
    """The ids that are planned work: the hand-test items are the author's test."""
    return [i for i in ids if i not in p.hand]


def ready_releases(now: dict) -> list[dict]:
    """The open releases whose features are all in dev and not all done: they wait for the hand test."""
    return [r for r in now["releases"] if r["features"] and r["dev"] == r["features"] > r["done"]]


def _release_step(p: Project, now: dict, ready: list[dict], todo: list[str]) -> dict:
    """A release is ready: close it when approved, else ask for the test, else build what the test asked."""
    v = now["version"]
    if approved(p, now):
        return _step("/release --close", True, f"fecha {ready[0]['name']}; o PR e a tag são seus (`--act`)",
                     kind="publish")
    if not tested(p, now):
        return _step(None, True, f"teste a build de `{p.integration or 'dev'}` e me mande as notas: `/flow <notas>`",
                     kind="test")
    if not todo:
        return _step(None, True, f"o teste da v{v} não aprovou e não há nada a construir: teste de novo e "
                                 "me mande as notas, `/flow <notas>`", kind="retest")
    return _step("/feature <o pack do 1º da lista> --dont-ask", False,
                 f"o teste da v{v} pediu mudanças: constrói o pack do primeiro da lista; "
                 f"{ready[0]['name']} espera o teste seguinte", brief="pack", kind="build")


def _pack_step(now: dict, todo: list[str]) -> dict:
    """One pack per call, in the release's order; the last pack left also composes the release."""
    for r in now["releases"]:
        left = [(k, [f for f in fs if f in todo]) for k, fs in r["packs"]]
        left = [(k, ids) for k, ids in left if ids]
        if not left:
            continue
        k, ids = left[0]
        last = len(left) == 1
        fresh = all(now["state"].get(f, "todo") == "todo" for f in r["ids"])
        after = f" ({len(left) - 1} pack{'s' if len(left) > 2 else ''} depois dele)"
        return _step(f"/feature [{', '.join(ids)}] --dont-ask" + (" --release" if last else ""), False,
                     f"constrói o {k} de {r['name']}" + (" e monta o release" if last else after),
                     ids, brief=r["name"] if fresh else None, kind="build")
    return _step("/feature <o pack do 1º da lista> --dont-ask --release", False,
                 "constrói o pack do primeiro item da lista de prioridade e monta o release", brief="pack",
                 kind="build")


def _auto_step(p: Project, now: dict) -> dict:
    """The next step, by the flow's priority: publish, the ready release, what is underway, the requests,
    the next pack, the release of what is in dev."""
    pl = piles(now)
    if pl["review"] or (pl["built"] and p.ship == "pr"):
        return _step("/pr", True, "o texto dos PRs está pronto; abrir, mergear e publicar é seu (`--act`)",
                     kind="publish")
    todo = planned(p, pl["todo"])
    ready = ready_releases(now)
    if ready:
        return _release_step(p, now, ready, todo)
    doing = planned(p, pl["doing"])
    if doing:
        return _step(f"/feature [{', '.join(doing)}] --dont-ask", False, "termina o que está em andamento", doing,
                     kind="build")
    if any(r["status"] == ASKED for r in inbox(p)):
        return _step("/roadmap --dont-ask", False, "adota os pedidos de outros projetos", kind="ask")
    if todo:
        return _pack_step(now, todo)
    if pl["dev"]:
        return _step("/feature --release --dont-ask", False, f"monta o release com os {len(pl['dev'])} em dev",
                     kind="build")
    return _step(None, True, "o plano está vazio: me conte o que você quer, `/flow <ideias>`", kind="empty")


def briefing(p: Project, now: dict, target: str) -> list[str]:
    """The plan of what a build is about to start (F24): a release by its name, or packs by their ids."""
    rel = next((r for r in now["releases"] if r["name"].lower() == target.strip().lower()), None)
    if rel:
        title, sees, packs = rel["name"], rel["sees"], [k for k, _ in rel["packs"]]
    else:
        packs = [x.strip() for x in target.split(",") if x.strip()]
        missing = [k for k in packs if k not in now["all_packs"]]
        if missing or not packs:
            raise SystemExit(f"flow: no release or pack named {target!r}")
        title, sees = " + ".join(f"{k} {now['all_packs'][k]['name']}" for k in packs), ""
    out = [f"### 📋 O plano: {title}", ""] + ([sees, ""] if sees else [])
    out += ["| Pack | Id | Feature | Estado | Depende de |", "|---|---|---|---|---|"]
    left = 0
    for k in packs:
        for f in now["all_packs"].get(k, {}).get("features", []):
            st = now["state"].get(f, "todo")
            left += st in ("todo", "doing")
            out.append(f"| {k} | {f} | {now['names'].get(f) or now['titles'].get(f, '')[:80]} | {st} | "
                       f"{now['deps'].get(f, '')} |")
    out += ["", f"{left} a construir em {len(packs)} pack{'s' if len(packs) != 1 else ''}"]
    return out


# Above this many packs left in an open release, one automatic /flow builds them all before it stops (F23).
AUTO_PACKS_WARN = 3


def prepare_auto(p: Project, now: dict) -> list[dict]:
    """Is the repo ready for `mode: auto` (F23)? What blocks it (🔴), what will weigh (⚠️), what is ready
    (✅). The skill adds one check the script cannot read: flow.md says how to run the tests."""
    out = []
    add = lambda level, check, why: out.append({"level": level, "check": check, "why": why})
    red = [w for w in warnings(p) if w.startswith(WRONG)]
    for w in red:
        add(WRONG, "configuração", w[len(WRONG):].strip() + " · corrija o `flow.json`")
    if not red:
        add("✅", "configuração", "sem aviso vermelho")
    seen, _ = observe(p, now["state"], STATES)
    if seen:
        add(WRONG, "estados", f"o git discorda do checklist em {len(seen)} ({', '.join(list(seen)[:5])}) · `flow.py --sync --fix`")
    else:
        add("✅", "estados", "o checklist confere com o git")
    if not p.hand or not any(h in now.get("listed", []) for h in p.hand):
        add(WRONG, "teste na mão", "nenhum item de teste na mão no checklist · `hand_proof` e a linha `T1` aberta")
    else:
        add("✅", "teste na mão", f"{', '.join(sorted(p.hand))} no checklist")
    if p.ship == "pr":
        add("⚠️", "ship: pr", "o automático para a cada pack, para você abrir o PR")
    pl = piles(now)
    todo = set(pl["todo"]) | set(pl["doing"])
    for r in now["releases"]:
        left = [k for k, fs in r.get("packs", []) if any(f in todo for f in fs)]
        if len(left) > AUTO_PACKS_WARN:
            add("⚠️", "release grande", f"{r['name']}: um `/flow` constrói {len(left)} packs antes de parar no teste")
    if git(p.root, "status", "--porcelain", "--untracked-files=no"):
        add("⚠️", "árvore suja", "há mudanças sem commit: o primeiro passo vai parar nelas")
    if not now["features"] and not pl["dev"]:
        add("⚠️", "plano vazio", "o primeiro `/flow` vai pedir as suas ideias")
    return out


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
            row[col] = left.pop(row[0])
            lines[k] = "| " + " | ".join(row) + " |"
    missing = sorted(left, key=_order)
    if len(left) < len(changes):
        path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return missing


def warnings(p: Project) -> list[str]:
    """What is wrong or chosen in the project's config: the git `root` lands in, and its preset.
    The header prints them; the workspace counts them and lists the red ones."""
    why = repo_warning(p)
    return ([f"{WRONG} {why}"] if why else []) + preset_drift(p)


def repo_warning(p: Project) -> str | None:
    """The git that `root` lands in must be the project's own, not a repo above it (a workspace's)."""
    top = git(p.root, "rev-parse", "--show-toplevel")
    if top is None:
        return None
    top, home = Path(top).resolve(), p.home.resolve()
    # A project inside a bigger repo (a monorepo) is fine; the mistake is a repo of its own right below
    # .claude/ that `root` does not name, so git answers from a repo above.
    own = [d for d in home.iterdir() if d.is_dir() and (d / ".git").exists()]
    if own and top != home and top in home.parents:
        return (f"`root` ({p.cfg.get('root', '.')}) cai no git de `{top}`, acima do projeto: aponte `root` em "
                f"`.claude/flow.json` para a pasta do repo do projeto, ou --sync e --ledger contam o repo errado")
    return None


# ---------------------------------------------------------------- commands

def _json(x, indent: int | None = None) -> None:
    print(json.dumps(x, ensure_ascii=False, indent=indent))


def cmd_preset(args) -> None:
    _json(preset(args.preset), 2)


def cmd_workspace(args) -> None:
    ws = Workspace.find(Path.cwd())
    if ws is None:
        sys.exit(f"flow: no .claude/{WORKSPACE} from here up")
    print("\n".join(workspace_table(ws)))


def cmd_requests(args, p: Project, now: dict) -> None:
    """--inbox, what the others ask of this project; --requests, what it asks of them."""
    if not p.ws or not p.name:
        sys.exit(f"flow: {p.title} is in no workspace (.claude/{WORKSPACE} above it, naming its folder)")
    rows, way, column = (inbox(p), "para", "from") if args.inbox else (own_requests(p, now), "de", "to")
    if args.json:
        _json(rows, 1)
    elif not rows:
        print(f"nenhum pedido aberto {way} `{p.name}`")
    else:
        new = sum(1 for r in rows if r["status"] == ASKED)
        print(f"📨 {len(rows)} pedido(s) {way} `{p.name}`, {new} sem adotar\n")
        print("\n".join(request_table(rows, column)))


def cmd_top(args, p: Project, now: dict) -> None:
    print(top(now, args.top))


def cmd_notes(args, p: Project, now: dict) -> None:
    try:
        fates = parse_fates(args.fates)
    except ValueError as e:
        sys.exit(f"flow: --fates {e}; nothing written")
    print(notes_line(*hand_test(p, now, args.notes, fates, args.conflicts)))
    print(satisfaction_line(satisfaction(p)))


def cmd_canon(args, p: Project, now: dict) -> None:
    print("\n".join(canon_delta(*canon(p, now, args.canon))))


def cmd_remedy(args, p: Project, now: dict) -> None:
    r = remedy(p)
    _json(r, 1) if args.json else print(remedy_line(r))


def cmd_quadrant(args, p: Project, now: dict) -> None:
    rows = quadrants(p)
    if args.json:
        _json({"releases": rows, "debt_streak": debt_streak(rows)}, 1)
    else:
        print("\n".join(quadrant_table(rows)) if rows else "nenhum canon de release no ledger ainda")


def cmd_ledger(args, p: Project, now: dict) -> None:
    if git(p.root, "rev-parse", "--verify", "--quiet", f"{args.ledger}^{{commit}}") is None:
        why = repo_warning(p)
        sys.exit(f"flow: --ledger {args.ledger} is not a commit of {p.root}; nothing written"
                 + (f"\nflow: {why}" if why else ""))
    line = ledger(p, now, args.ledger, [i for i in args.ids.split(",") if i], args.model, args.tests, args.kind)
    block = line.pop("block", [])
    print(json.dumps(line, ensure_ascii=False, default=int))
    if block:
        print("\n" + "\n".join(block))


def cmd_sync(args, p: Project, now: dict) -> None:
    seen, notes = observe(p, now["state"], STATES)
    why = repo_warning(p)
    for n in ([why] if why else []) + notes:
        print(f"! {n}")
    if not seen:
        print("estados conferem com o git")
    for i, s in seen.items():
        print(f"{i}: {now['state'][i]} -> {s}")
    if args.fix and seen:
        for i in write_states(p, seen):
            print(f"! {i} não está no checklist: estado não escrito")
        now = plan(p)
    if args.json:
        cmd_json(args, p, now)


def cmd_json(args, p: Project, now: dict) -> None:
    _json({**now, "name": p.name, "workspace": str(p.ws.home) if p.ws else None, "piles": piles(now),
           "next": suggest(p, now), "inbox": inbox(p), "asked": own_requests(p, now)}, 1)


def cmd_auto(args, p: Project, now: dict) -> None:
    flags = tuple("--" + f.lstrip("-") for f in args.flags.replace(",", " ").split())
    _json(auto_step(p, now, args.go, flags))


def cmd_brief(args, p: Project, now: dict) -> None:
    print("\n".join(briefing(p, now, args.brief)))


def cmd_prepare_auto(args, p: Project, now: dict) -> None:
    _json(prepare_auto(p, now))


def cmd_next(args, p: Project, now: dict) -> None:
    print(next_line(p, now))


def cmd_header(args, p: Project, now: dict) -> None:
    """No command: where the project stands, and what changed --since a saved plan or a git revision."""
    before = None
    if args.since:
        before = plan(p, args.since[4:]) if args.since.startswith("git:") else \
            json.loads(Path(args.since).read_text(encoding="utf-8"))
    print("\n".join(header(p, now, before)))
    extra = details(now, before) + request_lines(p, now) + [f"- {line}" for line in warnings(p)]
    if extra:
        print("\n" + "\n".join(extra))
    if args.save:
        args.save.parent.mkdir(parents=True, exist_ok=True)
        args.save.write_text(json.dumps(now, ensure_ascii=False, indent=1), encoding="utf-8")


# The option that calls each command. With more than one typed, the first of the table runs, so the order is
# part of the behavior: --json comes after the commands that take it as their format.
ANYWHERE = {"preset": cmd_preset, "workspace": cmd_workspace}  # need no project
COMMANDS = {"inbox": cmd_requests, "requests": cmd_requests, "top": cmd_top, "notes": cmd_notes, "canon": cmd_canon,
            "remedy": cmd_remedy, "quadrant": cmd_quadrant, "ledger": cmd_ledger, "sync": cmd_sync, "json": cmd_json,
            "auto": cmd_auto, "brief": cmd_brief, "prepare_auto": cmd_prepare_auto, "next": cmd_next}


def command(table: dict, args):
    return next((run for name, run in table.items() if getattr(args, name)), None)


def options() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(prog="flow.py", description=__doc__.splitlines()[0])
    ap.add_argument("--save", type=Path, metavar="FILE")
    ap.add_argument("--since", metavar="FILE|git:REV")
    ap.add_argument("--top", type=int, metavar="N")
    ap.add_argument("--next", action="store_true")
    ap.add_argument("--auto", action="store_true")
    ap.add_argument("--go", action="store_true")
    ap.add_argument("--flags", default="")
    ap.add_argument("--brief")
    ap.add_argument("--prepare-auto", action="store_true")
    ap.add_argument("--sync", action="store_true")
    ap.add_argument("--fix", action="store_true")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--ledger", metavar="REV")
    ap.add_argument("--canon", metavar="RELEASE")
    ap.add_argument("--quadrant", action="store_true")
    ap.add_argument("--remedy", action="store_true")
    ap.add_argument("--notes", metavar="VERSION")
    ap.add_argument("--fates", default="")
    ap.add_argument("--conflicts", type=int, default=0)
    ap.add_argument("--ids", default="")
    ap.add_argument("--model", default="")
    ap.add_argument("--tests", default="")
    ap.add_argument("--kind", default="feature", choices=["feature", "release"])
    ap.add_argument("--preset", choices=sorted(PRESETS))
    ap.add_argument("--workspace", action="store_true")
    ap.add_argument("--inbox", action="store_true")
    ap.add_argument("--requests", action="store_true")
    ap.add_argument("--project", metavar="NAME")
    return ap


# ---------------------------------------------------------------- main

def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass
    args = options().parse_args(argv)
    run = command(ANYWHERE, args)
    if run:
        run(args)
        return 0
    p = Project.find(Path.cwd(), args.project)
    (command(COMMANDS, args) or cmd_header)(args, p, plan(p))
    return 0


if __name__ == "__main__":
    sys.exit(main())
