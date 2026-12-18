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
import datetime as dt
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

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


def git(cwd: Path, *args: str) -> str | None:
    run = subprocess.run(["git", "-C", str(cwd), *args], capture_output=True, text=True, encoding="utf-8")
    return run.stdout.strip() if run.returncode == 0 else None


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
    seen, _ = observe(p, now)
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


# ---------------------------------------------------------------- git and the provider

def _github_prs(p: Project) -> tuple[dict, set, list[str]]:
    """The open PRs by branch, the branches whose PR was merged into the integration branch, and a note
    when the provider could not be asked."""
    if p.provider != "github":
        return {}, set(), []
    if not shutil.which("gh"):
        return {}, set(), ["gh ausente: PRs não conferidos"]

    def gh(*extra):
        out = subprocess.run(["gh", "pr", "list", "--limit", "200", "--json", "number,headRefName", *extra],
                             cwd=p.root, capture_output=True, text=True, encoding="utf-8")
        return json.loads(out.stdout or "[]") if out.returncode == 0 else None

    open_ = gh("--state", "open")
    merged = gh("--state", "merged", "--base", p.integration)
    notes = ["gh falhou: PRs não conferidos"] if open_ is None or merged is None else []
    return {pr["headRefName"]: pr for pr in open_ or []}, {pr["headRefName"] for pr in merged or []}, notes


def _observed_state(p: Project, names: list[str], prs: dict, merged_prs: set, merge_parents: set) -> str:
    """What git and the provider prove of one feature's branch."""
    local = next((n for n in names if not n.startswith("origin/")), names[0])
    branch = local.removeprefix("origin/")
    if git(p.root, "rev-parse", local) in merge_parents or branch in merged_prs:
        return "dev"
    return "review" if branch in prs else "doing"


def _merge_parents(repo: Path, integ: str | None) -> set[str]:
    """The tips merge commits of the integration branch brought in. A branch is in dev when a merge commit
    brought it (not a fast-forward, which git cannot tell from a branch just cut from dev), or when the
    provider says its PR was merged."""
    if not integ:
        return set()
    lines = (git(repo, "log", "--merges", "--format=%P", integ) or "").splitlines()
    return {sha for line in lines for sha in line.split()[1:]}


def _branches_of(refs: list[str], prefix: str, i: str) -> list[str]:
    return [r for r in refs if re.search(rf"(^|/){re.escape(prefix)}{re.escape(i)}(-|$)", r, re.I)]


def observe(p: Project, now: dict) -> tuple[dict[str, str], list[str]]:
    """The states git and the provider can prove, and the notes of what could not be checked."""
    repo = p.root
    if git(repo, "rev-parse", "--git-dir") is None:
        return {}, ["sem git: nada observado"]
    if not p.integration:
        return {}, ["sem branches.integration: só o estado escrito vale"]
    prefix = p.branches.get("feature", "feature/")
    integ = next((r for r in (f"origin/{p.integration}", p.integration)
                  if git(repo, "rev-parse", "--verify", "--quiet", r)), None)
    notes = [] if integ else [f"branch `{p.integration}` não existe ainda"]
    refs = (git(repo, "for-each-ref", "--format=%(refname:short)", "refs/heads", "refs/remotes") or "").splitlines()
    prs, merged_prs, gh_notes = _github_prs(p)
    notes += gh_notes
    merge_parents = _merge_parents(repo, integ)
    rank = {s: k for k, s in enumerate(STATES)}
    seen = {}
    for i, s in now["state"].items():
        names = _branches_of(refs, prefix, i)
        if s == "done" or not names:
            continue
        obs = _observed_state(p, names, prs, merged_prs, merge_parents)
        if rank[obs] > rank[s]:
            seen[i] = obs
    return seen, notes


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


# ---------------------------------------------------------------- the ledger

def ledger(p: Project, now: dict, base: str, ids: list[str], model: str, tests: str, kind: str) -> dict:
    repo = p.root
    head = git(repo, "rev-parse", "--short=7", "HEAD")
    stat = git(repo, "diff", "--shortstat", f"{base}..HEAD") or ""
    num = lambda word: int(m[1]) if (m := re.search(rf"(\d+) {word}", stat)) else 0
    line = {
        "at": dt.datetime.now().astimezone().isoformat(timespec="seconds"),
        "project": p.title, "kind": kind, "version": now["version"], "ids": ids,
        "model": model, "flow": (HERE.parent / "VERSION").read_text().strip() if (HERE.parent / "VERSION").is_file() else "?",
        "base": base, "head": head,
        "commits": int(git(repo, "rev-list", "--count", f"{base}..HEAD") or 0),
        "files": num("files? changed"), "insertions": num("insertions?"), "deletions": num("deletions?"),
        "tests": tests,
    }
    if kind == "feature":
        line["block"] = feature_canon(p, line)
    path = p.home / p.cfg.get("ledger", ".claude/flow-ledger.jsonl")
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps({k: v for k, v in line.items() if k != "block"}, ensure_ascii=False, default=int) + "\n")
    keep_out_of_git(path)
    return line


# The canon block's measures, from the most solid to the softest (the solidity 1 to 5 is their only weight),
# as the table "Solidez e zonas" of canon/references/principles.md (F33, T29):
# (summary field, name, principle, better "down" or "up", unit,
# solidity, the green bound, the red bound). Going down, a value up to green is 🟢 and above red is 🔴;
# going up, from green is 🟢 and below red is 🔴; between them, 🟡.
CANON_MEASURES = [
    ("module_cycles", "ciclos", "C1", "down", "n", "●●●●●", 0, 0),
    ("modules_in_cycles", "módulos em ciclo", "C1", "down", "n", "●●●●●", 0, 0),
    ("propagation_cost", "propagação", "C1", "down", "%", "●●●●○", 0.10, 0.30),
    ("cross_package_commit_ratio", "commits cruzados", "C1", "down", "%", "●●●○○", 0.20, 0.50),
    ("complexity_excess_over_10", "excesso de complexidade", "C4", "down", "n", "●●●○○", 50, 300),
    ("reached_by_tests_ratio", "cobertura de testes", "C2", "up", "%", "●●○○○", 0.80, 0.60),
    ("files_over_4k_tokens", "arquivos grandes", "C5", "down", "n", "●●○○○", 0, 2),
    ("dead_candidates", "código morto", "C8", "down", "n", "●●○○○", 0, 5),
    ("closure_tokens_median", "fecho (mediana)", "C5", "down", "k", "●○○○○", 10000, 25000),
    ("closure_tokens_p90", "fecho (p90)", "C5", "down", "k", "●○○○○", 25000, 50000),
]


def ledger_lines(p: Project) -> list[dict]:
    path = p.home / p.cfg.get("ledger", ".claude/flow-ledger.jsonl")
    if not path.is_file():
        return []
    out = []
    for line in path.read_text(encoding="utf-8").splitlines():
        try:
            out.append(json.loads(line))
        except json.JSONDecodeError:
            continue
    return out


def measure_canon(p: Project) -> dict:
    """canon_stats over the project's repo: ~1 s and no model tokens. It runs as a program and its JSON is all
    the two share, never an import (T43). When it fails, the error is the last line it wrote."""
    script = HERE.parent.parent / "canon" / "scripts" / "canon_stats.py"
    out = subprocess.run([sys.executable, str(script), str(p.root)], capture_output=True, encoding="utf-8",
                         errors="replace")
    if out.returncode:
        raise RuntimeError((out.stderr.strip().splitlines() or ["canon_stats failed"])[-1])
    return json.loads(out.stdout)


def last_canon(p: Project, but: str | None = None) -> dict | None:
    """The last canon of the ledger; with `but`, of a release other than that one (F38): a release measured
    again compares with the release before it, never with itself."""
    return next((l for l in reversed(ledger_lines(p)) if l.get("kind") == "canon" and l.get("release") != but), None)


def canon(p: Project, now: dict, release: str) -> tuple[dict, dict | None]:
    """The canon of a release (F11): canon_stats over the project's repo, one `kind: canon` line in the
    ledger, and the canon line before it, to compare."""
    data = measure_canon(p)
    prev = last_canon(p, but=release)
    line = {
        "at": dt.datetime.now().astimezone().isoformat(timespec="seconds"),
        "project": p.title, "kind": "canon", "release": release, "version": now["version"],
        "flow": (HERE.parent / "VERSION").read_text().strip() if (HERE.parent / "VERSION").is_file() else "?",
        "head": git(p.root, "rev-parse", "--short=7", "HEAD"),
        "languages": data["graph"]["languages_analyzed"],
        "summary": data["summary"],
    }
    path = p.home / p.cfg.get("ledger", ".claude/flow-ledger.jsonl")
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(line, ensure_ascii=False, default=int) + "\n")
    keep_out_of_git(path)
    return line, prev


def _measure(x, unit: str = "n") -> str:
    """A measure as people write it: tokens in k, ratios in %, counts whole."""
    if x is None:
        return "—"
    if unit == "k":
        return f"{int(x / 100 + 0.5) / 10:.1f}k"
    if unit == "%":
        return f"{round(x * 100)}%"
    return str(round(x)) if isinstance(x, float) else str(x)


def zone(x, good: str, green, red) -> str:
    if x is None:
        return ""
    if good == "down":
        return "🟢" if x <= green else "🔴" if x > red else "🟡"
    return "🟢" if x >= green else "🔴" if x < red else "🟡"


# The canon's score Q (F34): each measure's health z between 0 (at red) and 1 (at green), averaged by the
# solidity. "módulos em ciclo" is the same fact as "ciclos" and stays out of the sum, so a cycle counts once.
# A change smaller than CANON_EPS is noise: the score stayed (the dead band of the theory, "O placar").
CANON_EPS = 0.01
SAME_FACT = {"modules_in_cycles"}


def health(x, good: str, green, red) -> float | None:
    if x is None:
        return None
    if green == red:
        return 1.0 if (x <= green if good == "down" else x >= green) else 0.0
    z = (red - x) / (red - green)
    return max(0.0, min(1.0, z))


def canon_score(summary: dict | None, over: set | None = None) -> float | None:
    """`over`: only these measures, so two scores compare over the measures both have (T36: a measure
    added later is missing from the lines before it)."""
    num = den = 0.0
    for k, _, _, good, _, solid, green, red in CANON_MEASURES:
        z = health((summary or {}).get(k), good, green, red)
        if z is None or k in SAME_FACT or (over is not None and k not in over):
            continue
        w = solid.count("●")
        num, den = num + w * z, den + w
    return num / den if den else None


def measured(*summaries: dict | None) -> set:
    """The measures every one of these summaries has a value for."""
    return {m[0] for m in CANON_MEASURES if all((s or {}).get(m[0]) is not None for s in summaries)}


def score_line(q: float | None, before: float | None, same: tuple | None = None, new: list | None = None) -> str:
    """The score in one line, with its trend since the release before; never a goal of the agent. `same`:
    the two scores over the measures both lines have, which the trend compares; `new`: the measures the
    line before lacked, named, so a measure added since is no trend (T36)."""
    if q is None:
        return "nota do canon: —"
    out = f"nota do canon **{q:.0%}**"
    if before is None:
        return out
    a, b = same if same and None not in same else (q, before)
    trend = "=" if abs(a - b) < CANON_EPS else "▲ melhor" if a > b else "▼ pior"
    return out + f" · antes {before:.0%} · {trend}" + (f" · sem comparar: {', '.join(new)}" if new else "")


def canon_block(what: str, version: str, summary: dict, prev: dict | None) -> list[str]:
    """The canon block (F32, F33): one shape, whatever happened, at the feature and at the release. The
    measures from the most solid to the softest, before → now with the zone of now, and the trend since
    the release before, judged by the principle: ▲ pior, ▼ melhor, = igual. It is pasted as it prints,
    right above the 🔒 line of the report; the rows that got worse are the canon's notes for /test-notes.
    The solidity prints on the first row of its group only (F37), so each weight reads as one merged cell."""
    since = f"desde {prev.get('release')} (v{prev.get('version')})" if prev else "primeiro canon do projeto: a linha de base"
    rows, trend, zones, last = [], {"pior": 0, "melhor": 0, "igual": 0}, {"🟢": 0, "🟡": 0, "🔴": 0}, None
    for k, name, _, good, unit, solid, green, red in CANON_MEASURES:
        a, b = (prev or {}).get("summary", {}).get(k), summary.get(k)
        z = zone(b, good, green, red)
        zones[z] = zones.get(z, 0) + 1
        if a is None or b is None or _measure(a, unit) == _measure(b, unit):  # as the block shows them (F39)
            how, cell = "igual", "="
        else:
            up = b > a
            how = "melhor" if up == (good == "up") else "pior"
            cell = f"{'▲' if up else '▼'} {how}"
        trend[how] += 1
        rows.append(f"| {solid if solid != last else ''} | {name} | {_measure(a, unit)} → {_measure(b, unit)} {z} | {cell} |")
        last = solid
    return [f"#### 🔬 Canon · {what} · v{version} · {since}", "",
            f"{trend['pior']} pioraram · {trend['melhor']} melhoraram · {trend['igual']} iguais · "
            f"zonas 🟢 {zones['🟢']} 🟡 {zones['🟡']} 🔴 {zones['🔴']}", "",
            _score_line(summary, prev.get("summary") if prev else None), "",
            "| | Medida | Antes → agora | |", "|:-:|---|--:|:-:|", *rows]


def _score_line(now: dict, before: dict | None) -> str:
    if before is None:
        return score_line(canon_score(now), None)
    both = measured(now, before)
    new = [m[1] for m in CANON_MEASURES if m[0] in measured(now) - both]
    return score_line(canon_score(now), canon_score(before), (canon_score(now, both), canon_score(before, both)), new)


def canon_delta(line: dict, prev: dict | None) -> list[str]:
    """The block of a release's canon line, against the release before."""
    return canon_block(line["release"], line["version"], line["summary"], prev)


def feature_canon(p: Project, line: dict) -> list[str]:
    """The canon at the end of a batch (F32): measured now, against the last release's canon, and kept in
    the batch's ledger line. A repo canon_stats cannot read says so in the block's place."""
    what = ", ".join(line["ids"]) or line["kind"]
    try:
        summary = measure_canon(p)["summary"]
    except Exception as e:  # the canon never stops the batch: it is a measure, not a gate
        return [f"#### 🔬 Canon · {what} · v{line['version']} · não medido: {e}"]
    line["canon"] = {m[0]: summary.get(m[0]) for m in CANON_MEASURES}
    line["canon"]["funcs_complexity_over_10"] = summary.get("funcs_complexity_over_10")  # the series before T36
    return canon_block(what, line["version"], summary, last_canon(p))


# The fates of the triage of /test-notes, and what each is for the satisfaction S_t = a / (a + d) (F20).
FATES = {
    "aprovou": "approve",
    "entrou": "demand", "alterado": "demand", "adaptado": "demand",
    "fundido": "neutral", "saiu": "neutral", "já estava": "neutral", "já existe": "neutral",
    "respondido": "neutral", "decisão": "neutral",
}


def parse_fates(text: str) -> dict[str, int]:
    out: dict[str, int] = {}
    for part in filter(None, (x.strip() for x in text.split(","))):
        name, _, n = part.partition("=")
        name = name.strip().lower()
        if name not in FATES or not n.strip().isdigit():
            raise ValueError(f"{part!r}: the fates are {', '.join(FATES)}, each as name=count")
        out[name] = out.get(name, 0) + int(n)
    return out


def hand_test(p: Project, now: dict, version: str, fates: dict[str, int], conflicts: int) -> tuple[dict, dict | None]:
    """The hand test of a version (F20): the fates of its triage, one `kind: notes` line in the ledger with the
    satisfaction S_t, and the notes line before it, to compare. The canon's notes never come in here."""
    a = sum(n for f, n in fates.items() if FATES[f] == "approve")
    d = sum(n for f, n in fates.items() if FATES[f] == "demand")
    prev = next((l for l in reversed(ledger_lines(p)) if l.get("kind") == "notes"), None)
    line = {
        "at": dt.datetime.now().astimezone().isoformat(timespec="seconds"),
        "project": p.title, "kind": "notes", "version": version or now["version"],
        "flow": (HERE.parent / "VERSION").read_text().strip() if (HERE.parent / "VERSION").is_file() else "?",
        "notes": sum(fates.values()), "fates": fates, "approve": a, "demand": d,
        "satisfaction": round(a / (a + d), 3) if a + d else None, "conflicts": conflicts,
    }
    path = p.home / p.cfg.get("ledger", ".claude/flow-ledger.jsonl")
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(line, ensure_ascii=False) + "\n")
    keep_out_of_git(path)
    return line, prev


# One face per fifth of the satisfaction, from 0 to 1 (F28).
FACES = ("😞", "🙁", "😐", "🙂", "😄")


def face(s: float) -> str:
    return FACES[min(int(s * len(FACES)), len(FACES) - 1)]


# The satisfaction of the last tests, pooled (F35): approvals and demands summed over the last SAT_WINDOW
# notes lines, so a test of one note weighs one note, never a whole test.
SAT_WINDOW = 3


def _vkey(v) -> tuple:
    return tuple(int(x) if x.isdigit() else 0 for x in str(v).split("."))


def satisfaction(p: Project, upto: str | None = None) -> dict | None:
    """S̄ of the last tests; with `upto`, of the last tests of that version and the ones before it."""
    last = [l for l in ledger_lines(p) if l.get("kind") == "notes"
            and (upto is None or _vkey(l.get("version")) <= _vkey(upto))][-SAT_WINDOW:]
    a, d = sum(l.get("approve", 0) for l in last), sum(l.get("demand", 0) for l in last)
    if not a + d:
        return None
    return {"S": a / (a + d), "approve": a, "demand": d, "tests": len(last)}


def satisfaction_line(sat: dict | None) -> str | None:
    if sat is None:
        return None
    n = sat["tests"]
    return (f"{face(sat['S'])} S̄ = {sat['S']:.2f} · {'o último teste' if n == 1 else f'os {n} últimos testes'}: "
            f"{sat['approve']} aprovação, {sat['demand']} demanda")


# The quadrant of a release (F36): the satisfaction of its tests (high from SAT_HIGH) against where the score
# of the canon went since the release before (a change under CANON_EPS stayed). The goal is the corner (1, 1);
# ρ = 1 − D is how close the release got (the theory, "O estado do projeto").
SAT_HIGH = 0.5
QUADRANTS = {("high", "up"): "✅ saudável", ("high", "same"): "saudável, vigiando", ("high", "down"): "⚠️ a dívida",
             ("low", "up"): "arrumando a coisa errada", ("low", "same"): "o problema está na instrução",
             ("low", "down"): "🔴 tudo mal"}
DEBT = "⚠️ a dívida"


def quadrants(p: Project, last: int = 3) -> list[dict]:
    """The last releases of the ledger in the quadrant, oldest first, each with its score, its change, S̄
    and ρ. A release measured twice counts by its last canon."""
    by = {}
    for l in ledger_lines(p):
        if l.get("kind") == "canon":
            by.pop(l.get("release"), None)
            by[l.get("release")] = l
    rows, prev = [], None
    for name, l in by.items():
        now = l.get("summary")
        q, sat = canon_score(now), satisfaction(p, upto=l.get("version"))
        row = {"release": name, "version": l.get("version"), "Q": q, "dQ": None, "S": sat and sat["S"],
               "rho": None, "quadrant": None}
        if q is not None and prev is not None:
            both = measured(now, prev)  # a measure added since is no change (T36)
            a, b = canon_score(now, both), canon_score(prev, both)
            row["dQ"] = a - b if a is not None and b is not None else None
        if q is not None and row["S"] is not None:
            row["rho"] = 1 - (((1 - row["S"]) ** 2 + (1 - q) ** 2) / 2) ** 0.5
            if row["dQ"] is not None:
                move = "same" if abs(row["dQ"]) < CANON_EPS else "up" if row["dQ"] > 0 else "down"
                row["quadrant"] = QUADRANTS[("high" if row["S"] >= SAT_HIGH else "low", move)]
        rows.append(row)
        prev = now if q is not None else prev
    return rows[-last:]


def debt_streak(rows: list[dict]) -> int:
    """How many releases in a row, up to the last, fell in the debt: one reserves a pack of the canon in the
    next plan; two need the author's yes to close."""
    n = 0
    for r in reversed(rows):
        if r["quadrant"] != DEBT:
            break
        n += 1
    return n


def quadrant_table(rows: list[dict]) -> list[str]:
    pct = lambda x: "—" if x is None else f"{x:.0%}"
    out = ["| Release | Nota | Variação | S̄ | Proximidade do alvo | Quadrante |", "|---|:-:|:-:|:-:|:-:|---|"]
    for r in rows:
        dq = "—" if r["dQ"] is None else f"{r['dQ'] * 100:+.1f} pt"
        s = "—" if r["S"] is None else f"{face(r['S'])} {r['S']:.2f}"
        out.append(f"| v{r['version']} {r['release']} | {pct(r['Q'])} | {dq} | {s} | {pct(r['rho'])} | {r['quadrant'] or '—'} |")
    n = debt_streak(rows)
    if n == 1:
        out += ["", "⚠️ **Reserva:** o último release caiu na dívida; o próximo plano reserva um pack para o remédio "
                    "da medida que mais puxa a nota."]
    elif n >= 2:
        out += ["", f"🛑 **Freio:** {n} releases seguidos na dívida; o próximo só fecha com o sim do autor, e o plano "
                    "reserva um pack para o remédio."]
    return out


# The remedy of each measure (F42, the theory's "Os remédios"): four remedies for the ten measures, each a
# recipe in canon/remedies/ that /canon <measure> reads. Only proposes items; /feature builds them.
REMEDIES = {"module_cycles": "modularizar", "modules_in_cycles": "modularizar", "propagation_cost": "modularizar",
            "cross_package_commit_ratio": "modularizar", "complexity_excess_over_10": "simplificar",
            "reached_by_tests_ratio": "testar o que existe", "files_over_4k_tokens": "modularizar",
            "dead_candidates": "apagar", "closure_tokens_median": "modularizar", "closure_tokens_p90": "modularizar"}
SAFETY_NET = "reached_by_tests_ratio"


def remedy(p: Project) -> dict | None:
    """Which remedy runs after a release's canon (F43): among the measures 🔴, or 🟡 and worse than the
    release before, the one that pulls the score most (solidity × distance from green). With the tests' reach
    🔴, testing what exists comes first, whatever the pull of the others (the safety net before surgery)."""
    canons = [l for l in ledger_lines(p) if l.get("kind") == "canon"]
    if not canons:
        return None
    now = canons[-1]
    before = next((l for l in reversed(canons) if l.get("release") != now.get("release")), None)
    picks = []
    for k, name, _, good, unit, solid, green, red in CANON_MEASURES:
        x, a = now.get("summary", {}).get(k), (before or {}).get("summary", {}).get(k)
        z = health(x, good, green, red)
        if z is None:
            continue
        worse = a is not None and _measure(a, unit) != _measure(x, unit) and (x > a) == (good == "down")
        zn = zone(x, good, green, red)
        if zn == "🔴" or (zn == "🟡" and worse):
            picks.append({"measure": name, "field": k, "value": _measure(x, unit), "zone": zn,
                          "pull": solid.count("●") * (1 - z), "remedy": REMEDIES[k], "release": now.get("release")})
    if not picks:
        return {"remedy": None, "release": now.get("release")}
    net = next((m for m in picks if m["field"] == SAFETY_NET and m["zone"] == "🔴"), None)
    best = max(picks, key=lambda m: m["pull"])
    return {**(net or best), "safety_net": net is not None and net is not best, "others": len(picks) - 1}


def remedy_line(r: dict | None) -> str:
    if r is None:
        return "nenhum canon de release no ledger ainda"
    if r["remedy"] is None:
        return f"💊 nenhum remédio depois de {r['release']}: nenhuma medida 🔴, nem 🟡 piorando"
    out = (f"💊 **{r['remedy']}** · {r['measure']} {r['value']} {r['zone']} · puxão {r['pull']:.2f} · "
           f"`/canon {r['remedy'].split()[0]}`")
    if r["safety_net"]:
        out += " · a rede antes da cirurgia: a cobertura está 🔴, testar vem antes de qualquer outro remédio"
    return out


def notes_line(line: dict, prev: dict | None) -> str:
    s = line["satisfaction"]
    head = (f"{face(s)} Sₜ = {s:.2f} · {line['approve']} aprovação, {line['demand']} demanda" if s is not None
            else "Sₜ: nenhuma nota conta (nem aprovação nem demanda)")
    head += f", {line['conflicts']} conflito{'s' if line['conflicts'] != 1 else ''}"
    if prev is None:
        return head + " · primeiro teste do projeto"
    b = prev.get("satisfaction")
    if s is None or b is None:
        return head + f" · antes (v{prev.get('version')}) sem comparação"
    arrow = "▲" if s > b else "▼" if s < b else "="
    return head + f" · antes {b:.2f} (v{prev.get('version')}) {arrow}"


def keep_out_of_git(path: Path) -> str | None:
    """The ledger is written after the commit it counts, so it can never be in that commit: it stays out of
    git, ignored by the repo that holds it. Returns the .gitignore written, if one was."""
    top = git(path.parent, "rev-parse", "--show-toplevel")
    if top is None:
        return None
    if subprocess.run(["git", "-C", str(path.parent), "check-ignore", "-q", str(path)]).returncode == 0:
        return None
    top = Path(top)
    rel = path.resolve().relative_to(top.resolve()).as_posix()
    ignore = top / ".gitignore"
    text = ignore.read_text(encoding="utf-8") if ignore.is_file() else ""
    sep = "" if not text or text.endswith("\n") else "\n"
    ignore.write_text(f"{text}{sep}# Flow's ledger: written after each batch, never committed\n/{rel}\n",
                      encoding="utf-8")
    return str(ignore)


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


# ---------------------------------------------------------------- main

def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass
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
    args = ap.parse_args(argv)

    if args.preset:
        print(json.dumps(preset(args.preset), ensure_ascii=False, indent=2))
        return 0
    if args.workspace:
        ws = Workspace.find(Path.cwd())
        if ws is None:
            sys.exit(f"flow: no .claude/{WORKSPACE} from here up")
        print("\n".join(workspace_table(ws)))
        return 0
    p = Project.find(Path.cwd(), args.project)
    now = plan(p)
    if args.inbox or args.requests:
        if not p.ws or not p.name:
            sys.exit(f"flow: {p.title} is in no workspace (.claude/{WORKSPACE} above it, naming its folder)")
        rows = inbox(p) if args.inbox else own_requests(p, now)
        if args.json:
            print(json.dumps(rows, ensure_ascii=False, indent=1))
        elif not rows:
            print(f"nenhum pedido aberto {'para' if args.inbox else 'de'} `{p.name}`")
        else:
            new = sum(1 for r in rows if r["status"] == ASKED)
            print(f"📨 {len(rows)} pedido(s) {'para' if args.inbox else 'de'} `{p.name}`, {new} sem adotar\n")
            print("\n".join(request_table(rows, "from" if args.inbox else "to")))
        return 0
    if args.top:
        print(top(now, args.top))
        return 0
    if args.notes:
        try:
            fates = parse_fates(args.fates)
        except ValueError as e:
            sys.exit(f"flow: --fates {e}; nothing written")
        line, prev = hand_test(p, now, args.notes, fates, args.conflicts)
        print(notes_line(line, prev))
        print(satisfaction_line(satisfaction(p)))
        return 0
    if args.canon:
        line, prev = canon(p, now, args.canon)
        print("\n".join(canon_delta(line, prev)))
        return 0
    if args.remedy:
        r = remedy(p)
        print(json.dumps(r, ensure_ascii=False, indent=1) if args.json else remedy_line(r))
        return 0
    if args.quadrant:
        rows = quadrants(p)
        if args.json:
            print(json.dumps({"releases": rows, "debt_streak": debt_streak(rows)}, ensure_ascii=False, indent=1))
        else:
            print("\n".join(quadrant_table(rows)) if rows else "nenhum canon de release no ledger ainda")
        return 0
    if args.ledger:
        if git(p.root, "rev-parse", "--verify", "--quiet", f"{args.ledger}^{{commit}}") is None:
            why = repo_warning(p)
            sys.exit(f"flow: --ledger {args.ledger} is not a commit of {p.root}; nothing written"
                     + (f"\nflow: {why}" if why else ""))
        line = ledger(p, now, args.ledger, [i for i in args.ids.split(",") if i], args.model, args.tests, args.kind)
        block = line.pop("block", [])
        print(json.dumps(line, ensure_ascii=False, default=int))
        if block:
            print("\n" + "\n".join(block))
        return 0
    if args.sync:
        seen, notes = observe(p, now)
        why = repo_warning(p)
        if why:
            notes.insert(0, why)
        for n in notes:
            print(f"! {n}")
        if not seen:
            print("estados conferem com o git")
        for i, s in seen.items():
            print(f"{i}: {now['state'][i]} -> {s}")
        if args.fix and seen:
            missing = write_states(p, seen)
            for i in missing:
                print(f"! {i} não está no checklist: estado não escrito")
            now = plan(p)
        if not args.json:
            return 0
    if args.json:
        print(json.dumps({**now, "name": p.name, "workspace": str(p.ws.home) if p.ws else None,
                          "piles": piles(now), "next": suggest(p, now), "inbox": inbox(p),
                          "asked": own_requests(p, now)}, ensure_ascii=False, indent=1))
        return 0
    if args.auto:
        print(json.dumps(auto_step(p, now, args.go, tuple("--" + f.lstrip("-") for f in args.flags.replace(",", " ").split())), ensure_ascii=False))
        return 0
    if args.brief:
        print("\n".join(briefing(p, now, args.brief)))
        return 0
    if args.prepare_auto:
        print(json.dumps(prepare_auto(p, now), ensure_ascii=False))
        return 0
    if args.next:
        print(next_line(p, now))
        return 0
    before = None
    if args.since:
        before = plan(p, args.since[4:]) if args.since.startswith("git:") else \
            json.loads(Path(args.since).read_text(encoding="utf-8"))
    print("\n".join(header(p, now, before)))
    extra = details(now, before) + request_lines(p, now)
    extra += [f"- {line}" for line in warnings(p)]
    if extra:
        print("\n" + "\n".join(extra))
    if args.save:
        args.save.parent.mkdir(parents=True, exist_ok=True)
        args.save.write_text(json.dumps(now, ensure_ascii=False, indent=1), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
