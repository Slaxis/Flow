"""Where a Flow project stands, read from its plan files and from git: the size of the plan, the piles
of the states, the open releases, the next skill to run, and the ledger. No model tokens are spent here.

    python flow.py                      the header, the piles and the open releases
    python flow.py --save S.json        ... and keep the numbers in S.json
    python flow.py --since S.json       ... with what changed since S.json (or git:REV, docs in git)
    python flow.py --top 10             the bar of a priority list of 10
    python flow.py --next               the one skill to run next
    python flow.py --auto [--go] [--flags subagents,verify]   the next step of the automatic /flow, as JSON
    python flow.py --config [FLAGS]     the flags this project keeps on; with FLAGS (subagents,no-hostile), keep them
    python flow.py --brief RELEASE|P1,P2   the plan of a release or of packs before they are built
    python flow.py --sync [--fix]       compare the states with git and the provider; --fix writes them
    python flow.py --ledger REV --ids A1,A2 [--model M] [--tests P/F/S] [--kind feature|release]
                    [--hostile bugs=1,old=2,hypotheses=0,questions=1,accepted=0,tokens=90000]
                    [--effort low|medium|high] [--flags verify]
                                        append one line for a closed batch, counted from REV to HEAD, with what
                                        it really cost, read from the sessions of the agent; a
                                        batch also prints its canon block, against the last release's
    python flow.py --canon RELEASE      measure the canon when a release is composed: one `kind: canon` line in
                                        the ledger, and what changed since the canon of the release before
    python flow.py --remedy             after a release's canon, the remedy that runs: the measure 🔴, or 🟡 and
                                        worse, that pulls the score most; tests first when their reach is 🔴
    python flow.py --quadrant           the last 3 releases in the quadrant: the score, S̄, ρ, and the reserve
                                        or the brake when they fell in the debt
    python flow.py --energy             the energy of a feature, by mode and effort
    python flow.py --leap [ID] [--flags dont-ask,verify] [--effort high] [--go]
                                        the track: what is left up to the pointer of the release, and after it;
                                        with ID, moves the pointer there first; then the command that builds it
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
      "flags": {"subagents": true},             optional: the flags kept on or off (--config writes them)
      "core": ["src/engine.py"],                optional: the files where a mistake costs most; a feature that
                                                touches one gets two angles of the hostile review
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

from energy import energy_line, energy_table, moment, per_feature, short
from gitwatch import git, observe
from plan import (DEFAULTS, Plan, Project, STATES, WORKSPACE, Workspace, _order, version, versions_in,
                  versions_proved, write_states)
from scoreboard import (REVIEWED, _vkey, canon, canon_delta, counts, debt_streak, hand_test, ledger, ledger_lines, notes_line, parse_notes,
                        instruction_quality, quality_line, quadrant_table, quadrants, remedy, remedy_line, satisfaction, satisfaction_line, to_correct)
from rc import (ASKED_FIX, MOVED_ON, NO_RC, PROVEN, holds, move_lines, move_problems, proof, proof_lines, prover_test, tally, users, verdict_lines,
                verdicts)
from turn import turn_block
from track import move_pointer, pointer, refusal, stretch, track_header, track_moves, track_problems, track_table

HERE = Path(__file__).resolve().parent
ICON = {"todo": "📋", "doing": "🔨", "built": "📦", "review": "👀", "dev": "🧪", "done": "✅"}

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
    out, differs, wrong = [], [], set()
    if name and name not in PRESETS:  # the values beside it are still checked (F64)
        out.append(f"{WRONG} preset `{name}` não existe (há {', '.join(PRESETS)})")
    for key, allowed in ALLOWED.items():
        value = p.cfg.get(key)
        if value is not None and value not in allowed:
            wrong.add(key)
            out.append(f"{WRONG} `{key}: {value}` não é um valor do Flow ({' ou '.join(allowed)})")
    review = p.cfg.get("review")
    if review is not None and not (isinstance(review, int) and not isinstance(review, bool) and review >= 0):
        out.append(f"{WRONG} `review: {review}` deveria ser um número de aprovações, 0 ou mais")
    if name not in PRESETS:  # a wrong value is wrong with or without a preset (F64); only the comparison needs one
        return out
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
    theirs = cache.get(target.home) or cache.setdefault(target.home, Plan.load(target))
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
        if git(checkout, "merge-base", "--is-ancestor", f"v{ver}", "HEAD") is not None \
                or holds(checkout, target.root, f"v{ver}"):
            out.update(status=IN_USE, note=f"{item}, v{ver}: já está em `{path}`; feche o pedido com `done`")
        else:
            out["note"] = f"{item}, v{ver}: atualize `{path}`"
    return out


def own_requests(now: Plan) -> list[dict]:
    p = now.project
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
        theirs = cache.get(other.home) or cache.setdefault(other.home, Plan.load(other))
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
        now = Plan.load(p)
        pl = now.piles()
        new = sum(1 for r in inbox(p) if r["status"] == ASKED)
        nxt = next_line(now, short=True)
        out.append(f"| {name} | {p.title} | {now['version']} | " + " | ".join(str(len(pl[k])) for k in STATES[:5])
                   + f" | {new or ''} | {count} | {nxt} |")
    out += [""] + reds if reds else []
    for name in ws.projects:  # under the table: the rc each library has in proof, and who proved it (F112)
        pr = (p := ws.project(name)) and proof(p)
        out += [""] + proof_lines(pr) if pr else []
    return out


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


def header(now: Plan, before: dict | None = None) -> list[str]:
    p = now.project
    done, planned = len(now["done"]), len(now["features"])
    row = [f"{len(now['packs'])}{_delta(now, before, 'packs')}",
           f"{planned}{_delta(now, before, 'features')}",
           f"{done}{_delta(now, before, 'done', up=CLOSES, down=WRONG)}",
           _bar(done, done + planned)]
    out = [f"### {p.title} · v{now['version']}", "",
           "| packs | features planejadas | feitas | plano feito |", "|:-:|:-:|:-:|:--|",
           "| " + " | ".join(row) + " |", ""]
    pl = now.piles()
    shown = [s for s in STATES if s not in ("todo", "done")]
    if not p.integration:
        shown = [s for s in shown if pl[s]]
    parts = [f"{ICON['todo']} {len(pl['todo'])} todo"]
    parts += [f"{ICON[s]} {len(pl[s])} {s}{light(len(pl[s]), p.limits.get(s))}" for s in shown]
    out.append(" · ".join(parts))
    for r in now["releases"]:
        out.append(f"🚀 **{r['name']}** · {r['done']}/{r['features']} feitas"
                   + (f", {r['dev']} em dev" if p.integration else "") + f" · {_bar(r['done'], r['features'], 8)}")
    out += track_header(now)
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
        out += [f"- {STILL} {line}" for line in track_moves(now, before)]
    if now["doing"]:
        out.append(f"- {STILL} em andamento: {', '.join(now['doing'])}")
    if now["loose"]:
        out.append(f"- {WRONG} fora de pack: {', '.join(now['loose'])}")
    if now["unknown"]:
        out.append(f"- {WRONG} num pack, sem item no Backlog: {', '.join(now['unknown'])}")
    return out + [f"- {WRONG} {line}" for line in track_problems(now) + move_problems(now)]


def request_lines(now: Plan) -> list[str]:
    p = now.project
    out = []
    new = [r["key"] for r in inbox(p) if r["status"] == ASKED]
    if new:
        out.append(f"- 📨 pedidos de outros projetos sem adotar: {', '.join(new)}")
    for r in own_requests(now):
        if r["status"] in (DELIVERED, IN_USE, LOST):
            out.append(f"- {REQ_ICON[r['status']]} {r['id']} → {r['to']}: {r['note']}")
    pr = proof(p)
    if pr:
        out.append(f"- 🧪 `{pr['tag']}` em prova: {tally(pr)}")
    return out + move_lines(now)


def top(now: dict, n: int) -> str:
    done, planned = len(now["done"]), len(now["features"])
    total = done + planned
    n = min(n, planned)
    if not total:
        return "[" + "░" * TOP_W + "]\nnada planejado"
    d = round(done / total * TOP_W)
    t = max(1, round(n / total * TOP_W)) if n else 0
    return f"[{'█' * d}{'▓' * t}{'░' * max(0, TOP_W - d - t)}]\n{done} feitas · +{n} com esta lista · faltam {planned - n}"


def _dev_hint(now: Plan, pl: dict, doing: list[str], todo: list[str]) -> tuple[str | None, str]:
    """What the features in dev ask for: the next step itself, or a note for the step that comes.
    The author tests releases, not batches (decision 0008): features in dev do not stop the work. The hand
    test comes first only when a composed release waits only for it (G4); with nothing left to build, the
    next step is to compose the release."""
    p = now.project
    if not pl["dev"]:
        return None, ""
    ready = [r["name"] for r in now.ready_releases()]
    if ready:
        return _ready_hint(now, ", ".join(ready), doing, todo), ""
    unfold = now.unfolding()
    if unfold and not doing:
        return f"👉 `/roadmap unfold {unfold[0]}` · {_packs(unfold[1])} ainda não tem features: {unfold[0]} espera por ele.", ""
    if not doing and not todo:
        return f"👉 `/feature --release` · {len(pl['dev'])} em dev: monta o release e pede o teste na mão.", ""
    return None, f" · 🧪 {len(pl['dev'])} em dev; `/feature --release` quando quiser testar"


def _packs(ids: list[str]) -> str:
    return f"o pack {ids[0]}" if len(ids) == 1 else f"os packs {', '.join(ids)}"


def _ready_hint(now: Plan, names: str, doing: list[str], todo: list[str]) -> str:
    """What a release that waits only for its test asks of the author, after what the last test said (F61)."""
    dev, v = now.project.integration or "dev", now["version"]
    build = f" [{', '.join(doing)}]" if doing else ""
    wait = proof_wait(now, doing + todo)
    if wait:  # a library that names provers: what its proof waits for (F113)
        return f"👉 {wait} · ou teste aqui e mande `/test-notes`; fecha {names}."
    return {
        "close": f"👉 `/release --close` · {closed_by(now)}: fecha {names}.",
        "test": f"👉 teste a build de `{dev}` e mande `/test-notes`, depois `/release --close` · fecha {names}.",
        "yes": f"👉 `/test-notes {v}: tá bom` · o teste da v{v} não trouxe correção, nem disse se aprova {names}.",
        "retest": f"👉 teste de novo a build de `{dev}` e mande `/test-notes` · o teste da v{v} não aprovou {names}"
                  " e não há nada a construir.",
        "fix": f"👉 `/feature{build}` · o teste da v{v} pediu correção;"
               f" {names} espera o teste seguinte.",
    }[test_stage(now, doing + todo)]


def _publish_hint(p: Project, pl: dict) -> str | None:
    if pl["review"]:
        return f"👉 `/pr` · {len(pl['review'])} PR aberto ({', '.join(pl['review'][:5])}): ler votos e comentários."
    if pl["built"] and p.ship == "pr":
        return f"👉 `/pr` · {len(pl['built'])} construída sem PR ({', '.join(pl['built'][:5])})."
    return None


def _request_hint(p: Project, waiting: str = "") -> str | None:
    new = [r["key"] for r in inbox(p) if r["status"] == ASKED]
    return f"👉 `/roadmap` · {len(new)} pedido de outro projeto sem adotar ({', '.join(new[:5])}){waiting}." if new else None


def _work_hint(p: Project, pl: dict, doing: list[str], todo: list[str], waiting: str) -> str:
    if doing:
        return f"👉 `/feature [{', '.join(doing)}]` · em andamento{waiting}."
    if not waiting and any(i in p.hand for i in pl["doing"]):
        return f"👉 teste a versão e mande `/test-notes` · o teste na mão ({', '.join(sorted(p.hand))}) está aberto."
    if p.limits.get("built") and len(pl["built"]) >= p.limits["built"]:
        return "👉 entregue antes de construir mais: a pilha `built` está cheia."
    asked = _request_hint(p, waiting)
    if asked:
        return asked
    if todo:
        return f"👉 `/feature` · a próxima da lista (ou `/checklist` para escolher){waiting}."
    return "👉 `/roadmap` · o plano está vazio: hora de planejar."


def suggest(now: Plan) -> str:
    """The next skill, by the flow's priority: finish before starting. First what waits to be published,
    then what the features in dev ask for, then the work."""
    p = now.project
    pl = now.piles()
    publish = _publish_hint(p, pl)
    if publish:
        return publish
    leap = _leap_step(now, one=not flags_on(p)["dont-ask"])
    if leap:
        return (_starts_new(now, leap) and _request_hint(p)) or \
            (f"👉 `{leap['run']}` · {leap['why']}." if leap["run"] else f"👉 {leap['why']}.")
    doing, todo = now.underway(), now.planned(pl["todo"])
    step, waiting = _dev_hint(now, pl, doing, todo)
    return step or _work_hint(p, pl, doing, todo, waiting)


def hand_tests(p: Project, version: str) -> list[dict]:
    return [l for l in ledger_lines(p) if l.get("kind") == "notes"
            and _vkey(l.get("version")) == _vkey(version)]


def own_test(now: Plan) -> bool:
    """The author's hand test of the version dev is at is recorded: its notes line in the ledger (F20), or
    the version named in the proof of the hand-test item."""
    p = now.project
    v = now["version"]
    if hand_tests(p, v):
        return True
    return any(version(v) in versions_proved(t) for t in now.get("hand_proofs", {}).values())


def own_approval(now: Plan) -> bool:
    """The hand test approves the version (F27): its last notes line has an approval and no
    correction left to build; an expansion goes to the next plan and holds nothing (F49).
    A proof written before the notes lines existed (F20) still counts as it did."""
    lines = hand_tests(now.project, now["version"])
    if lines:
        return lines[-1].get("approve", 0) > 0 and to_correct(lines[-1]) == 0
    return own_test(now)


def proved(now: Plan) -> dict | None:
    """Where the proof of a library by its provers stands (F113), read once per run; None when it names none."""
    if not hasattr(now, "_proved"):
        now._proved = prover_test(now.project, now["version"])
    return now._proved


def tested(now: Plan) -> bool:
    """A hand test of this version is recorded: the author's, here, or the one of every prover the library names."""
    return own_test(now) or (proved(now) or {}).get("state") in (PROVEN, ASKED_FIX)


def approved(now: Plan) -> bool:
    """The hand test approves the version: the author's own, or the ok of every prover of its newest rc (F113).
    Neither closes over the other: a request a prover opened against that rc holds the release the author approved,
    and a correction the author typed here holds it until an rc cut after those notes is proven."""
    pv = proved(now) or {}
    if own_approval(now):
        return pv.get("state") != ASKED_FIX
    if pv.get("state") != PROVEN:
        return False
    lines = hand_tests(now.project, now["version"])
    return not lines or to_correct(lines[-1]) == 0 or _after(pv.get("cut"), lines[-1].get("at"))


def _after(a: str | None, b: str | None) -> bool:
    try:
        return moment(a) > moment(b)
    except (TypeError, ValueError, AttributeError):
        return False


def closed_by(now: Plan) -> str:
    """Whose hand test lets the release close: the author's own, or the provers' (the words `/release` looks for)."""
    pv = proved(now)
    if pv and pv["state"] == PROVEN and not own_approval(now):
        return f"`{pv['tag']}` foi provada por {', '.join(now.project.provers)}"
    return f"o teste da v{now['version']} aprovou"


def proof_wait(now: Plan, work: list[str]) -> str | None:
    """What the proof of a library waits for, when it names provers, the release is not approved and the author
    typed no test of this version here; else None. A correction a prover asked, already in the plan (`work`), waits
    for nobody: it is built, as one the author's own test asked."""
    pv = proved(now)
    asked = bool(pv) and pv["state"] == ASKED_FIX
    if not pv or pv["state"] == PROVEN or (asked and work) or (own_test(now) and not asked):
        return None
    dev, v, who = now.project.integration or "dev", now["version"], ", ".join(pv["waits"])
    if pv["state"] == NO_RC:
        return f"a prova de {who} espera uma rc: a tag `v{v}-rc1` em `{dev}` abre a prova"
    if pv["state"] == MOVED_ON:
        return f"`{dev}` mudou depois de `{pv['tag']}`: a prova de {', '.join(now.project.provers)} vale para uma rc nova"
    if pv["state"] == ASKED_FIX:
        asked = ", ".join(f"{r['name']}:{i}" for r in pv["rows"] for i in r["requests"])
        return f"o teste de `{pv['tag']}` pediu {asked}: a correção vai numa rc nova"
    return f"`{pv['tag']}` espera a prova de {who}"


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


# The flags a project can keep on (F53, decision 0012): the modes each one can be kept in, and whether it is on
# when nobody says. What a build takes, `/flow --<flag>` also passes to it (F26); publishing is typed each time.
EVERY_MODE = ("manual", "semi", "auto")
KEPT_FLAGS = {"subagents": (EVERY_MODE, False), "verify": (EVERY_MODE, False), "hostile": (EVERY_MODE, True),
              "dont-ask": (("manual",), False), "tips": (EVERY_MODE, True)}  # tips: the 💡 and the 💬 of a triage (F95)
PASS_FLAGS = ("subagents", "verify", "hostile")
# F103: one word for how much Flow spends; medium is today's Flow. tips, dont-ask and every 🔒 stay out of it.
EFFORTS = {"low": {"hostile": False, "verify": False, "subagents": False}, "medium": {},
           "high": {"hostile": True, "verify": True, "subagents": True}}
TYPED_ONLY = ("act", "tracker")


def flag_words(text: str) -> dict[str, bool]:
    """`subagents,no-hostile`, with or without the dashes: each flag and whether it is on; the last one wins."""
    words = [w.lstrip("-") for w in text.replace(",", " ").split()]
    return {w.removeprefix("no-"): not w.startswith("no-") for w in words}


def refused(p: Project, flag: str) -> str | None:
    """Why this project cannot keep the flag, or None."""
    if flag in TYPED_ONLY:
        return f"`--{flag}` não fica ligada: publicar em seu nome se digita a cada vez"
    if flag not in KEPT_FLAGS:
        return f"`--{flag}` não é uma flag que se guarda (há {', '.join(f'--{f}' for f in KEPT_FLAGS)})"
    if p.mode not in KEPT_FLAGS[flag][0]:
        why = "em `auto` já é sempre assim" if p.mode == "auto" else "em `semi` tiraria o seu sim"
        return f"`--{flag}` só fica ligada em `manual`: {why}"
    return None


def kept(p: Project) -> dict[str, bool]:
    """The flags of flow.json that hold in this mode."""
    flags = p.cfg.get("flags")
    return {f: v for f, v in flags.items() if isinstance(v, bool) and not refused(p, f)} \
        if isinstance(flags, dict) else {}


def effort_of(p: Project, typed: str | None = None) -> str:
    """The effort of this call: typed, else kept in flow.json, else medium (F103)."""
    kept_one = p.cfg.get("effort")
    return typed or (kept_one if kept_one in tuple(EFFORTS) else "medium")


def flags_on(p: Project, typed: dict[str, bool] | None = None, effort: str | None = None) -> dict[str, bool]:
    """Each flag on or off: what was typed in this call, else what the project keeps, else the effort, else the
    default."""
    on = {**EFFORTS[effort_of(p, effort)], **kept(p), **(typed or {})}
    return {f: on.get(f, default) for f, (_, default) in KEPT_FLAGS.items()}


def flag_warnings(p: Project) -> list[str]:
    """A kept flag Flow cannot follow is wrong; one kept for another mode only waits for it."""
    effort = p.cfg.get("effort")
    wrong_effort = [] if effort is None or effort in tuple(EFFORTS) else \
        [f"{WRONG} `effort: {json.dumps(effort, ensure_ascii=False)}` não é um nível do Flow (low, medium ou high)"]
    return wrong_effort + _flag_warnings(p)


def _flag_warnings(p: Project) -> list[str]:
    flags = p.cfg.get("flags", {})
    if not isinstance(flags, dict):
        return [f"{WRONG} `flags` deveria ser um objeto, como {{\"subagents\": true}}"]
    out = [f"{WRONG} `flags.{f}: {json.dumps(v, ensure_ascii=False)}` deveria ser true ou false"
           for f, v in flags.items() if not isinstance(v, bool)]
    for f, v in flags.items():
        why = refused(p, f)
        if why and isinstance(v, bool):
            out.append(f"{STILL if f in KEPT_FLAGS else WRONG} `flags`: {why}")
    return out


def keep_flags(p: Project, words: dict[str, bool]) -> None:
    """Writes the flags typed now in flow.json; the others kept, and the rest of the file, stay as they are. One
    typed back to its default leaves the file, unless the effort kept speaks of it: there the default must be
    said to hold (F103)."""
    old = p.cfg.get("flags")
    back = {f for f, v in words.items() if f not in EFFORTS[effort_of(p)] and f in KEPT_FLAGS and v == KEPT_FLAGS[f][1]}
    flags = {**(old if isinstance(old, dict) else {}), **words}
    keep_member(p, "flags", {f: v for f, v in flags.items() if f not in back})


def keep_member(p: Project, key: str, value) -> None:
    """Writes one top-level member of flow.json, and the rest of the file as the author laid it out."""
    cfg = {**p.cfg, key: value}
    with p.cfg_path.open(encoding="utf-8", newline="") as f:
        text = f.read()
    member = f'{json.dumps(key)}: {json.dumps(value, ensure_ascii=False)}'

    def once(pairs):  # json keeps the last of two equal keys, so a doubled one would pass unseen
        if len({k for k, _ in pairs}) < len(pairs):
            raise ValueError("a key twice")
        return dict(pairs)

    def right(t: str) -> bool:
        try:
            return json.loads(t, object_pairs_hook=once) == cfg
        except ValueError:
            return False

    # The top-level member, whatever its value (an object, or what a hand left: nested or not), replaced in place;
    # a "flags" elsewhere (a project of `uses` with that name) is not it, so each one is tried (F100).
    tries = []
    for m in re.finditer(re.escape(json.dumps(key)) + r'\s*:\s*', text):
        try:
            end = json.JSONDecoder().raw_decode(text, m.end())[1]
        except ValueError:
            continue
        tries.append(text[:m.start()] + member + text[end:])
    eol = "\r\n" if "\r\n" in text else "\n"
    tries.append(re.sub(r"\s*\}\s*$", lambda _: f",{eol}  {member}{eol}}}{eol}", text))
    new = next((t for t in tries if right(t)), None)
    if new is None:  # laid out in a way the edit above does not know
        new = json.dumps(cfg, ensure_ascii=False, indent=2) + "\n"
    with p.cfg_path.open("w", encoding="utf-8", newline="") as f:
        f.write(new)
    p.cfg = cfg


def flags_table(p: Project) -> list[str]:
    held, on, effort = kept(p), flags_on(p), effort_of(p)
    by_effort = EFFORTS[effort]
    origin = lambda f: "guardada no projeto" if f in held else f"effort {effort}" if f in by_effort else "padrão"
    return [f"### ⚙️ As flags de {p.title} · modo `{p.mode}`", "", "| Flag | Agora | De onde |", "|---|:-:|---|",
            f"| effort | {effort} | {'guardado no projeto' if p.cfg.get('effort') in tuple(EFFORTS) else 'padrão'} |",
            *(f"| `--{f}` | {'✅ ligada' if on[f] else '— desligada'} | {origin(f)} |" for f in KEPT_FLAGS),
            "", "Guardar: `/flow config --subagents --no-hostile`, ou `/flow config --effort low` (low, medium, high). "
                "Digitada numa chamada, a flag vale só ali; uma flag vence o effort. "
                "`--act` e `--tracker` se digitam a cada vez."]


def _leap_step(now: Plan, one: bool = False) -> dict | None:
    """What the pointer of the release asks for (F106): the stretch up to it, all at once or only the next one; with
    the stretch built, to compose the release. None when there is no pointer, or the hand test is what comes next."""
    to, ids = pointer(now), stretch(now)
    if not to:
        return None
    if ids:
        left = f"falta{'m' if len(ids) != 1 else ''} {len(ids)} até o ponteiro {to}"
        if one:
            first = next((i for i in ids if now["state"][i] == "doing"), ids[0])  # finish before starting
            return _step(f"/feature {first}", False, f"a próxima da trilha; {left}", [first], kind="build")
        return _step(f"/feature [{', '.join(ids)}] --dont-ask --release", False,
                     f"constrói a trilha até o ponteiro {to} e monta o release", ids, brief=LEAP, kind="build")
    ids = now["track"]["ids"]
    built = [i for i in ids[:ids.index(to) + 1] if now["state"].get(i) in ("dev", "done") and i not in now["closed_in"]]
    inside = {i for r in now["releases"] for i in r["ids"]}
    waits = now.unfolding()  # composed, and one of its packs has no feature yet: the unfold is the step, not this one
    if any(i not in inside for i in built) or (now.piles()["dev"] and not now.ready_releases() and not waits):
        return _step("/feature --release" + ("" if one else " --dont-ask"), False,
                     f"o ponteiro {to} foi alcançado: monta o release para o seu teste", kind="build")
    if now.project.integration or waits:
        return None
    # With no integration branch what is built is `done`, never in `dev`, until the release takes a version: the test
    # is asked here, and nothing after the pointer starts.
    if test_stage(now, []) == "close":
        return _step("/release --close", True, "o teste aprovou: fecha o release do ponteiro", kind="publish")
    return _step(None, True, f"o ponteiro {to} foi alcançado: teste a v{now['version']} e me mande as notas: "
                             "`/flow <notas>`", kind="test")


def _starts_new(now: Plan, step: dict) -> bool:
    """A request of another project comes before starting anything new, and after finishing what is underway."""
    return bool(step["ids"]) and not any(now["state"][i] == "doing" for i in step["ids"])


def auto_step(now: Plan, go: bool = False, typed: dict[str, bool] | None = None, effort: str | None = None,
              leap: bool = False) -> dict:
    """The next step of the automatic /flow (decision 0009): the command it runs, and whether it stops
    there because what comes next is the author's (the hand test, publishing, the ideas). `brief` names
    what a build is about to start (a release, or the pack of the first priority): `auto` shows its plan
    and goes on, `semi` stops for the author's yes (`go`) first (F24, F25). `leap`: the author asked for the stretch
    now (`/leap`), so it comes before what the priority would put first."""
    p = now.project
    typed = typed or {}
    one = p.mode == "manual" and not flags_on(p, typed, effort)["dont-ask"]
    st = (_leap_step(now, one) if leap else None) or _auto_step(now, one)
    if st["run"] and st["run"].startswith("/feature"):
        on = flags_on(p, typed, effort)
        if effort:  # typed for this call: the feature reads the kept one by itself
            st["run"] += f" --effort {effort}"
        st["run"] += "".join(f" --{'' if on[f] else 'no-'}{f}" for f in PASS_FLAGS
                             if f in typed or on[f] != KEPT_FLAGS[f][1])  # /feature reads the kept ones by itself
    st["ignored"] = [f"--{'' if v else 'no-'}{f}" for f, v in typed.items() if f not in PASS_FLAGS]
    if p.mode == "semi" and st["brief"] and not go:
        st.update(then=st["run"], run=None, stop=True, kind="plan",
                  why="o plano antes de construir: `/flow yes` constrói, `/flow <o que mudar>` ajusta o plano")
    if p.cfg.get("explain") == "plain":
        st["where"] = where(st["kind"], st["run"])
        if st["stop"]:
            st["explain"] = EXPLAIN[st["kind"]]
    return st


def next_line(now: Plan, short: bool = False) -> str:
    """What `--next` says (the automatic step in `auto` and `semi`, the skill to run in `manual`); `short`,
    for the workspace's column (F44): up to the first explanation, the colon or the ` · `."""
    p = now.project
    if p.mode in ("auto", "semi"):
        st = auto_step(now)
        line = f"👉 `/flow` · vai rodar `{st['run']}`: {st['why']}." if st["run"] else f"👉 {st['why']}."
        return line.removeprefix("👉 ").split(":")[0].rstrip(".") if short else line
    line = suggest(now)
    return line.removeprefix("👉 ").split(" · ")[0] if short else line


def _step(run, stop, why, ids=None, brief=None, kind=None) -> dict:
    return {"run": run, "stop": stop, "why": why, "ids": ids, "brief": brief, "kind": kind}


def test_stage(now: Plan, work: list[str]) -> str:
    """Where a release ready to close stands, after what the hand test of this version said: `close` when it
    approved, `test` when there was none, `yes` when it asked no correction and did not say it approves, then
    `fix` while there is work to build and `retest` when there is none."""
    if approved(now):
        return "close"
    if not tested(now):
        return "test"
    lines = hand_tests(now.project, now["version"])
    if lines and to_correct(lines[-1]) == 0 and (proved(now) or {}).get("state") != ASKED_FIX:
        return "yes"
    return "fix" if work else "retest"


def _release_step(now: Plan, ready: list[dict], todo: list[str], doing: list[str]) -> dict:
    """A release is ready: close it when approved, else ask for the test, else build the corrections the test asked."""
    p = now.project
    v = now["version"]
    stage = test_stage(now, doing + todo)  # a correction already started is still to build (F70)
    if stage == "close":
        return _step("/release --close", True, f"{closed_by(now)}, fecha {ready[0]['name']}; o PR e a tag são seus "
                                               "(`--act`)", kind="publish")
    wait = proof_wait(now, doing + todo)
    if wait:  # a library that names provers waits for them, not for notes typed here (F113)
        return _step(None, True, f"{wait}; ou teste aqui e me mande as notas: `/flow <notas>`", kind="test")
    if stage == "test":
        return _step(None, True, f"teste a build de `{p.integration or 'dev'}` e me mande as notas: `/flow <notas>`",
                     kind="test")
    if stage == "yes":
        return _step(None, True, f"o teste da v{v} não trouxe correção, nem disse se aprova: `/flow tá bom` fecha "
                                 f"{ready[0]['name']}", kind="test")
    if stage == "retest":
        return _step(None, True, f"o teste da v{v} não aprovou e não há nada a construir: teste de novo e "
                                 "me mande as notas, `/flow <notas>`", kind="retest")
    if doing and not todo:  # nothing new starts: what is underway is all there is to build
        return _step(f"/feature [{', '.join(doing)}] --dont-ask", False,
                     f"o teste da v{v} pediu correções: termina o que está em andamento; "
                     f"{ready[0]['name']} espera o teste seguinte", doing, kind="build")
    return _step("/feature <o pack do 1º da lista> --dont-ask", False,
                 f"o teste da v{v} pediu correções: constrói o pack do primeiro da lista; "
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


def _auto_step(now: Plan, one: bool = False) -> dict:
    """The next step, by the flow's priority: publish, the ready release, what is underway, the requests,
    the next pack, the release of what is in dev. The pointer of the release comes before a planned one (F106)."""
    p = now.project
    pl = now.piles()
    if pl["review"] or (pl["built"] and p.ship == "pr"):
        return _step("/pr", True, "o texto dos PRs está pronto; abrir, mergear e publicar é seu (`--act`)",
                     kind="publish")
    asked = _step("/roadmap --dont-ask", False, "adota os pedidos de outros projetos", kind="ask") \
        if any(r["status"] == ASKED for r in inbox(p)) else None
    leap = _leap_step(now, one)
    if leap:
        return (_starts_new(now, leap) and asked) or leap
    todo, doing = now.planned(pl["todo"]), now.underway()
    ready = now.ready_releases()
    if ready:
        return _release_step(now, ready, todo, doing)
    if doing:
        return _step(f"/feature [{', '.join(doing)}] --dont-ask", False, "termina o que está em andamento", doing,
                     kind="build")
    unfold = now.unfolding()
    if unfold:
        return _step(None, True, f"{_packs(unfold[1])} de {unfold[0]} ainda não tem features: me conte o que ele "
                                 "traz, `/flow <ideias>`", kind="empty")
    if asked:
        return asked
    if todo:
        return _pack_step(now, todo)
    if pl["dev"]:
        return _step("/feature --release --dont-ask", False, f"monta o release com os {len(pl['dev'])} em dev",
                     kind="build")
    return _step(None, True, "o plano está vazio: me conte o que você quer, `/flow <ideias>`", kind="empty")


def briefing(now: Plan, target: str) -> list[str]:
    """The plan of what a build is about to start (F24): a release by its name, or packs by their ids."""
    if target.strip().lower() == LEAP and pointer(now):
        return track_table(now)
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


LEAP = "trilha"  # the brief of a leap: the stretch of the track, as `--brief` shows it


# Above this many packs left in an open release, one automatic /flow builds them all before it stops (F23).
AUTO_PACKS_WARN = 3


def prepare_auto(now: Plan) -> list[dict]:
    """Is the repo ready for `mode: auto` (F23)? What blocks it (🔴), what will weigh (⚠️), what is ready
    (✅). The skill adds one check the script cannot read: flow.md says how to run the tests."""
    p = now.project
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
    pl = now.piles()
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


def warnings(p: Project) -> list[str]:
    """What is wrong or chosen in the project's config: the git `root` lands in, and its preset.
    The header prints them; the workspace counts them and lists the red ones."""
    why = repo_warning(p)
    return ([f"{WRONG} {why}"] if why else []) + preset_drift(p) + flag_warnings(p) + prover_warnings(p)


def prover_warnings(p: Project) -> list[str]:
    """A prover is a project of the workspace that checks this library out (F113): any other name proves nothing."""
    using = {other.name.lower() for other, _ in users(p)} if p.ws and p.name else set()
    return [f"{WRONG} `provers: {n}` não é um projeto do workspace que usa `{p.name or p.title}`"
            for n in p.provers if n not in using]


def repo_warning(p: Project) -> str | None:
    """The git that `root` lands in must be the project's own, not a repo above it (a workspace's)."""
    top = git(p.root, "rev-parse", "--show-toplevel")
    if top is None:
        return None
    top, home = Path(top).resolve(), p.home.resolve()
    # A project inside a bigger repo (a monorepo) is fine; the mistake is a repo of its own right below
    # .claude/ that `root` does not name, so git answers from a repo above.
    # A checkout of a project of `uses`, or a submodule (its .git is a file), is another project's repo (F101).
    others = {(home / v).resolve() for v in p.cfg.get("uses", {}).values() if isinstance(v, str)}
    own = [d for d in home.iterdir() if d.is_dir() and (d / ".git").is_dir() and d.resolve() not in others]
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


def cmd_requests(args, now: Plan) -> None:
    """--inbox, what the others ask of this project; --requests, what it asks of them."""
    p = now.project
    if not p.ws or not p.name:
        sys.exit(f"flow: {p.title} is in no workspace (.claude/{WORKSPACE} above it, naming its folder)")
    rows, way, column = (inbox(p), "para", "from") if args.inbox else (own_requests(now), "de", "to")
    if args.json:
        return _json(rows, 1)
    if not rows:
        print(f"nenhum pedido aberto {way} `{p.name}`")
    else:
        new = sum(1 for r in rows if r["status"] == ASKED)
        print(f"📨 {len(rows)} pedido(s) {way} `{p.name}`, {new} sem adotar\n")
        print("\n".join(request_table(rows, column)))
    pr = proof(p) if args.inbox else None
    if pr:  # the rc this library has in proof, and where each project that uses it stands (F112)
        print("\n" + "\n".join(proof_lines(pr)))


def cmd_top(args, now: Plan) -> None:
    print(top(now, args.top))


def asked_of(now: Plan, typed: str) -> dict[str, list[str]]:
    """The requests a triage opened (`--asked R7,R8`), by the project asked. Each is an open request of the plan."""
    open_ = {r["id"]: r["to"] for r in now["requests"] if not r["closed"]}
    out: dict[str, list[str]] = {}
    for i in [w.strip() for w in typed.split(",") if w.strip()]:
        if i not in open_:
            raise ValueError(f"--asked {i}: no open request of this plan has that id")
        if i not in out.setdefault(open_[i], []):  # two notes that fell on one request name it once
            out[open_[i]].append(i)
    return out


def cmd_notes(args, now: Plan) -> None:
    p = now.project
    named = versions_in(args.notes)
    try:
        if args.notes and len(named) != 1:
            raise ValueError(f"{args.notes!r}: say the one version tested, as {now['version']}")
        fates, kinds = parse_notes(args.fates, args.kinds)
        if args.conflicts < 0:
            raise ValueError(f"--conflicts {args.conflicts}: a count is 0 or more")
        asked = asked_of(now, args.asked)
    except ValueError as e:
        sys.exit(f"flow: --notes {e}; nothing written")
    tested_version = ".".join(map(str, named.pop())) if named else now["version"]
    rcs = verdicts(p, asked)
    print(notes_line(*hand_test(p, now, tested_version, fates, kinds, args.conflicts, rcs)))
    print("\n".join(verdict_lines(rcs)), end="\n" if rcs else "")
    sat = satisfaction_line(satisfaction(p))
    if sat:
        print(sat)
    if flags_on(p, flag_words(args.flags))["tips"]:  # off: no word on the prompt (F95); q is still worked out from the ledger
        print(quality_line(instruction_quality(p)))


def cmd_canon(args, now: Plan) -> None:
    p = now.project
    print("\n".join(canon_delta(*canon(p, now, args.canon))))


def cmd_remedy(args, now: Plan) -> None:
    p = now.project
    r = remedy(p)
    _json(r, 1) if args.json else print(remedy_line(r))


def cmd_quadrant(args, now: Plan) -> None:
    p = now.project
    rows = quadrants(p)
    if args.json:
        _json({"releases": rows, "debt_streak": debt_streak(rows)}, 1)
    else:
        print("\n".join(quadrant_table(rows)) if rows else "nenhum canon de release no ledger ainda")


def cmd_ledger(args, now: Plan) -> None:
    p = now.project
    if git(p.root, "rev-parse", "--verify", "--quiet", f"{args.ledger}^{{commit}}") is None:
        why = repo_warning(p)
        sys.exit(f"flow: --ledger {args.ledger} is not a commit of {p.root}; nothing written"
                 + (f"\nflow: {why}" if why else ""))
    try:
        found = counts(args.hostile, REVIEWED, "counts of the hostile review") if args.hostile else None
    except ValueError as e:
        sys.exit(f"flow: --hostile {e}; nothing written")
    before = ledger_lines(p)
    line = ledger(p, now, args.ledger, [i for i in args.ids.split(",") if i], args.model, args.tests, args.kind, found,
                  {"mode": p.mode, "effort": effort_of(p, args.effort),
                   "flags": [f for f in PASS_FLAGS if flags_on(p, flag_words(args.flags), args.effort)[f]]})
    why = line.pop("why", None)
    print(json.dumps(line, ensure_ascii=False, default=int))
    print("\n" + ("\n".join(turn_block(line, before, now["names"], why)) if args.kind == "feature" else energy_line(line)))


def cmd_energy(args, now: Plan) -> None:
    p = now.project
    print("\n".join(energy_table(p.title, ledger_lines(p), EVERY_MODE, tuple(EFFORTS))))


def cmd_leap(args, now: Plan) -> None:
    """Bare, the track and where the pointer stands on it; with an id, moves the pointer there first. Then what runs."""
    p = now.project
    if args.leap:
        typed_id = args.leap.strip().lower()
        to = next((i for i in now["state"] if i.lower() == typed_id), args.leap.strip())
        why = refusal(now, to)
        if why:
            sys.exit(f"flow: {why}; nada foi gravado")
        move_pointer(p.root / p.cfg.get("roadmap", DEFAULTS["roadmap"]), to)
        now = Plan.load(p)
    typed = flag_words(args.flags)
    st = auto_step(now, args.go or typed.get("dont-ask", False), typed, args.effort, leap=True)
    ids = stretch(now)
    cost = estimate(now, len(ids), args.effort)
    if args.json:
        return _json({"track": now.get("track"), "stretch": ids, "estimate": cost, "step": st})
    print("\n".join(track_table(now)))
    if pointer(now):
        step = suggest(now) if p.mode == "manual" and not ids else \
            f"👉 `{st['run'] or st.get('then') or '/flow <notas>'}` · {st['why']}"
        print("\n" + (f"{cost}\n\n" if cost else "") + step)


def estimate(now: Plan, n: int, typed: str | None = None) -> str | None:
    """What a stretch of n features may cost: the mean measured in this mode and effort, or in all of them (F3)."""
    p = now.project
    lines, effort = ledger_lines(p), effort_of(p, typed)
    here, any_ = per_feature(lines, p.mode, effort), per_feature(lines)
    if not n or not any_:
        return None
    mean, seen = here or any_
    where = f"em `{p.mode}` × {effort}" if here else "de todos os modos e efforts, por falta de medida neste"
    return f"⚡ cerca de **{short(mean * n)}** de energia: {short(mean)} por feature, a média de {seen} {where}"


def cmd_sync(args, now: Plan) -> None:
    p = now.project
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
        now = Plan.load(p)
    if args.json:
        cmd_json(args, now)


def cmd_json(args, now: Plan) -> None:
    p = now.project
    _json({**now, "name": p.name, "workspace": str(p.ws.home) if p.ws else None, "piles": now.piles(),
           "next": suggest(now), "inbox": inbox(p), "asked": own_requests(now)}, 1)


def cmd_auto(args, now: Plan) -> None:
    _json(auto_step(now, args.go, flag_words(args.flags), args.effort))


def cmd_config(args, now: Plan) -> None:
    """The flags the project keeps on; with flags, writes them first. One refused, and nothing is written."""
    p = now.project
    words = flag_words(args.config)
    # turning off what cannot be kept takes nothing from the author: it cleans a leftover of another mode
    why = [w for w in (refused(p, f) for f, on in words.items() if on or f not in KEPT_FLAGS) if w]
    if why:
        sys.exit("flow: nada foi gravado\n" + "\n".join(f"- {w}" for w in why))
    if args.effort:  # first: the flags typed beside it are written against it
        keep_member(p, "effort", args.effort)
    if words:
        keep_flags(p, words)
    _json({**flags_on(p), "effort": effort_of(p)}) if args.json else print("\n".join(flags_table(p)))


def cmd_brief(args, now: Plan) -> None:
    print("\n".join(briefing(now, args.brief)))


def cmd_prepare_auto(args, now: Plan) -> None:
    _json(prepare_auto(now))


def cmd_next(args, now: Plan) -> None:
    print(next_line(now))


def cmd_header(args, now: Plan) -> None:
    """No command: where the project stands, and what changed --since a saved plan or a git revision."""
    p = now.project
    before = None
    if args.since:
        before = Plan.load(p, args.since[4:]) if args.since.startswith("git:") else \
            json.loads(Path(args.since).read_text(encoding="utf-8"))
    print("\n".join(header(now, before)))
    extra = details(now, before) + request_lines(now) + [f"- {line}" for line in warnings(p)]
    if extra:
        print("\n" + "\n".join(extra))
    if args.save:
        args.save.parent.mkdir(parents=True, exist_ok=True)
        args.save.write_text(json.dumps(now, ensure_ascii=False, indent=1), encoding="utf-8")


# The option that calls each command. With more than one typed, the first of the table runs, so the order is
# part of the behavior: --json comes after the commands that take it as their format.
ANYWHERE = {"preset": cmd_preset, "workspace": cmd_workspace}  # need no project
COMMANDS = {"inbox": cmd_requests, "requests": cmd_requests, "top": cmd_top, "notes": cmd_notes, "canon": cmd_canon,
            "remedy": cmd_remedy, "quadrant": cmd_quadrant, "ledger": cmd_ledger, "energy": cmd_energy,
            "leap": cmd_leap, "sync": cmd_sync, "config": cmd_config,
            "json": cmd_json, "auto": cmd_auto, "brief": cmd_brief, "prepare_auto": cmd_prepare_auto, "next": cmd_next}


def command(table: dict, args):
    return next((run for name, run in table.items() if getattr(args, name) not in (None, False)), None)


def dashed(argv: list[str]) -> list[str]:
    """`--config --subagents --no-hostile` as `--config=--subagents,--no-hostile`: argparse takes a value with
    dashes for an option; each flag after the first joins the same value (F96)."""
    out: list[str] = []
    i = next((k for k, a in enumerate(argv) if a == "--effort"), None)
    if i is not None:  # `--config --effort low --verify`: the level is no flag, so it goes to the end (F103)
        argv = argv[:i] + argv[i + 2:] + argv[i:i + 2]
    for a, after in zip(argv, [*argv[1:], ""]):
        if a == "--hostile" and "=" in after and not after.startswith("-"):
            out.append(a)  # the counts of the ledger, not the flag of the same name (F3)
        elif out and out[-1] in ("--config", "--flags") and not a.startswith("-"):
            out[-1] += f"={a}"  # `--config a,b` is `--config=a,b`, so a dashed flag after it joins too
        elif out and out[-1].split("=", 1)[0] in ("--config", "--flags") \
                and a.lstrip("-").removeprefix("no-") in (*KEPT_FLAGS, *TYPED_ONLY):
            out[-1] += f"{',' if '=' in out[-1] else '='}{a}"
        else:
            out.append(a)
    return out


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
    ap.add_argument("--config", nargs="?", const="", metavar="FLAGS")
    ap.add_argument("--effort", choices=tuple(EFFORTS))
    ap.add_argument("--prepare-auto", action="store_true")
    ap.add_argument("--sync", action="store_true")
    ap.add_argument("--fix", action="store_true")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--ledger", metavar="REV")
    ap.add_argument("--canon", metavar="RELEASE")
    ap.add_argument("--quadrant", action="store_true")
    ap.add_argument("--energy", action="store_true")
    ap.add_argument("--leap", nargs="?", const="", metavar="ID")
    ap.add_argument("--remedy", action="store_true")
    ap.add_argument("--notes", metavar="VERSION")
    ap.add_argument("--fates", default="")
    ap.add_argument("--kinds", default="")
    ap.add_argument("--conflicts", type=int, default=0)
    ap.add_argument("--asked", default="", metavar="R7,R8")
    ap.add_argument("--ids", default="")
    ap.add_argument("--model", default="")
    ap.add_argument("--tests", default="")
    ap.add_argument("--hostile", default="")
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
    args = options().parse_args(dashed(sys.argv[1:] if argv is None else argv))
    run = command(ANYWHERE, args)
    if run:
        run(args)
        return 0
    p = Project.find(Path.cwd(), args.project)
    (command(COMMANDS, args) or cmd_header)(args, Plan.load(p))
    return 0


if __name__ == "__main__":
    sys.exit(main())
