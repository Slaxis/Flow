"""What the calls that only read print: the header and its details, the workspace, the plan of a release, and the warnings of
the config. It decides nothing."""
from __future__ import annotations

from pathlib import Path

from release.asks import ASKED, inbox
from health.doctor import due
from sources.gitwatch import git, observe
from sources.lang import T, names, state_word
from ledger.ledger import unread_line
from pack import round as rounds
from pack.packview import plain_name
from project.notes import note_lines
from project.plan import Plan, STATES, _order
from project.project import Project
from project.releases import by_name, called
from project.workspace import Workspace
from project import yours
from release.rc import move_problems, proof, proof_lines, users
from health.satisfaction import satisfaction, satisfaction_line
from step.settings import CLOSES, GROWS, STILL, WRONG, flag_warnings, preset_drift
from step.steps import _alert, examined, short_line
from project.track import pointer, track_header, track_moves, track_problems, track_table

ICON = {"todo": "📋", "doing": "🔨", "built": "📦", "review": "👀", "dev": "🧪", "done": "✅"}
BAR, TOP_W = 10, 36


def workspace_table(ws: Workspace) -> list[str]:
    out = [f"### {ws.title}", "",
           T("ws.columns"),
           "|---|---|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|---|"]
    reds = []
    for name, path in ws.projects.items():
        p = Project.at(path, ws)
        if p is None:
            where = T("ws.row.no_folder") if not path.is_dir() else T("ws.row.no_flow")
            out.append(f"| {name} | | | | | | | | | | {where} |")
            continue
        warn = warnings(p)
        reds += [f"- {WRONG} {name}: {w.removeprefix(WRONG).strip()}" for w in warn if w.startswith(WRONG)]
        count = " ".join(f"{mark}{n}" for mark in (WRONG, STILL) if (n := sum(w.startswith(mark) for w in warn)))
        now = Plan.load(p)
        pl = now.piles()
        new = sum(1 for r in inbox(p) if r["status"] == ASKED)
        nxt = short_line(now)
        out.append(f"| {name} | {p.title} | {now['version']} | " + " | ".join(str(len(pl[k])) for k in STATES[:5])
                   + f" | {new or ''} | {count} | {nxt} |")
    out += [""] + reds if reds else []
    for name in ws.projects:  # under the table: the rc each library has in proof, and who proved it (F112)
        pr = (p := Project.named(ws, name)) and proof(p)
        out += [""] + proof_lines(pr) if pr else []
    return out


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


def _release_lines(now: Plan) -> list[str]:
    """The open releases: how far each is, or that it waits to be detailed."""
    out = []
    for r in now["releases"]:
        if not r["features"] and now.to_unfold(r):
            out.append(T("header.to_detail", name=called(r)))
            continue
        out.append(T("header.release", name=called(r), done=r["done"], all=r["features"])
                   + (T("header.in_dev", n=r["dev"]) if now.project.integration else "") + f" · {_bar(r['done'], r['features'], 8)}")
    return out


def header(now: Plan, before: dict | None = None) -> list[str]:
    p = now.project
    done, planned = len(now["done"]), len(now["features"])
    row = [f"{len(now['packs'])}{_delta(now, before, 'packs')}",
           f"{planned}{_delta(now, before, 'features')}",
           f"{done}{_delta(now, before, 'done', up=CLOSES, down=WRONG)}",
           _bar(done, done + planned)]
    out = [f"### {p.title} · v{now['version']}", "",
           T("header.columns"), "|:-:|:-:|:-:|:--|",
           "| " + " | ".join(row) + " |", ""]
    pl = now.piles()
    shown = [s for s in STATES if s not in ("todo", "done")]
    if not p.integration:
        shown = [s for s in shown if pl[s]]
    parts = [f"{ICON['todo']} {len(pl['todo'])} todo"]
    parts += [f"{ICON[s]} {len(pl[s])} {s}{light(len(pl[s]), p.limits.get(s))}" for s in shown]
    out += [] if p.result_only else [" · ".join(parts)]
    out += _release_lines(now) + track_header(now) + [line for line in [yours.line(now)] if line]
    sat = satisfaction_line(satisfaction(p))
    if sat and not p.result_only:
        out.append(sat)
    out += note_lines(p)
    unread = unread_line(p)
    if unread:
        out += ["", unread]
    return out


def details(now: dict, before: dict | None) -> list[str]:
    out = []
    if before is not None:
        was = set(before["features"]) | set(before["done"])
        now_all = set(now["features"]) | set(now["done"])
        for color, label, ids in (
            (GROWS, T("since.entered"), [i for i in now["features"] if i not in was]),
            (CLOSES, T("since.done"), [i for i in now["done"] if i not in set(before["done"])]),
            (CLOSES, T("since.left"), [i for i in before["features"] if i not in now_all]),
            (WRONG, T("since.reopened"), [i for i in now["features"] if i in set(before["done"])]),
            (GROWS, T("since.new_packs"), [k for k in now["packs"] if k not in set(before["packs"])]),
            (CLOSES, T("since.closed_packs"), [k for k in before["packs"] if k not in set(now["packs"])]),
        ):
            if ids:
                out.append(f"- {color} {label}: {', '.join(sorted(ids, key=_order))}")
        moved = [f"{i} {state_word(before.get('state', {}).get(i, '?'))}→{state_word(s)}" for i, s in now["state"].items()
                 if i in before.get("state", {}) and before["state"][i] != s and s != "done"]
        if moved:
            out.append(f"- {STILL} {T('since.moved')}: {', '.join(moved)}")
        out += [f"- {STILL} {line}" for line in track_moves(now, before)]
    if now["doing"]:
        out.append(f"- {STILL} {T('since.doing')}: {', '.join(now['doing'])}")
    if now["loose"]:
        out.append(f"- {WRONG} {T('since.loose')}: {', '.join(now['loose'])}")
    if now["unknown"]:
        out.append(f"- {WRONG} {T('since.unknown')}: {', '.join(now['unknown'])}")
    if gone := rounds.lost(now):
        out.append(f"- {WRONG} {T('since.lost')}: {', '.join(gone)}")
    return out + [f"- {WRONG} {line}" for line in track_problems(now) + move_problems(now)]


def doctor_lines(p: Project) -> list[str]:
    """The alert of the process (F167): while a remedy is due and the author did not accept it, every header says
    to call the doctor; a refusal is said with it, and the alert goes on."""
    call = None if p.result_only else due(examined(p))  # who reads only the result meets it as a step (F255)
    if not call or call["answer"] in ("yes", "unconfirmed"):
        return []
    refused = T("header.doctor_refused", on=call["on"]) if call["answer"] else ""
    return [f"{_alert(call)}{refused}: `/flow doctor`"]


def top(now: dict, n: int) -> str:
    done, planned = len(now["done"]), len(now["features"])
    total = done + planned
    n = min(n, planned)
    if not total:
        return "[" + "░" * TOP_W + "]\n" + T("top.none")
    d = round(done / total * TOP_W)
    t = max(1, round(n / total * TOP_W)) if n else 0
    return f"[{'█' * d}{'▓' * t}{'░' * max(0, TOP_W - d - t)}]\n{T('top.line', done=done, n=n, left=planned - n)}"


def briefing(now: Plan, target: str) -> list[str]:
    """The plan of what a build is about to start (F24): a release by its name, or packs by their ids."""
    if target.strip().lower() in {n.lower() for n in names("headers", "track")} and pointer(now):
        return track_table(now)
    rel = by_name(now["releases"], target)
    if rel:
        title, sees, packs = rel["name"], rel["sees"], [k for k, _ in rel["packs"]]
    else:
        packs = [x.strip() for x in target.split(",") if x.strip()]
        missing = [k for k in packs if k not in now["all_packs"]]
        if missing or not packs:
            raise SystemExit(f"flow: no release or pack named {target!r}")
        title, sees = " + ".join(f"{k} {plain_name(now['all_packs'][k]['name'])}" for k in packs), ""
    out = [T("brief.title", title=title), ""] + ([sees, ""] if sees else [])
    out += [T("brief.columns"), "|---|---|---|---|---|"]
    left = 0
    for k in packs:
        pack = now["all_packs"].get(k, {"name": "", "features": []})
        if not pack["features"]:
            out.append(f"| {k} | | {plain_name(pack['name'])} | {T('table.empty')} | |")
        for f in pack["features"]:
            st = now["state"].get(f, "todo")
            left += st in ("todo", "doing") and f not in now.yours
            out.append(f"| {k} | {f} | {now['names'].get(f) or now['titles'].get(f, '')[:80]} | {state_word(st)} | "
                       f"{now['deps'].get(f, '')} |")
    out += ["", T("brief.left", left=left, n=len(packs))]
    return out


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
        add(WRONG, T("prep.config"), w[len(WRONG):].strip() + T("prep.fix_config"))
    if not red:
        add("✅", T("prep.config"), T("prep.no_red"))
    seen, _ = observe(p, now["state"], STATES)
    if seen:
        add(WRONG, T("prep.states"), T("prep.states_differ", n=len(seen), ids=", ".join(list(seen)[:5])))
    else:
        add("✅", T("prep.states"), T("prep.states_same"))
    if not p.hand or not any(h in now.get("listed", []) for h in p.hand):
        add(WRONG, T("prep.hand"), T("prep.no_hand"))
    else:
        add("✅", T("prep.hand"), T("prep.hand_listed", ids=", ".join(sorted(p.hand))))
    if p.ship == "pr":
        add("⚠️", "ship: pr", T("prep.ship_pr"))
    pl = now.piles()
    todo = set(pl["todo"]) | set(pl["doing"])
    for r in now["releases"]:
        left = [k for k, fs in r.get("packs", []) if any(f in todo for f in now.planned(fs))]
        if len(left) > AUTO_PACKS_WARN:
            add("⚠️", T("prep.big"), T("prep.big_why", name=r["name"], n=len(left)))
    if git(p.root, "status", "--porcelain", "--untracked-files=no"):
        add("⚠️", T("prep.dirty"), T("prep.dirty_why"))
    if not now["features"] and not pl["dev"]:
        add("⚠️", T("prep.empty"), T("prep.empty_why"))
    return out


def warnings(p: Project) -> list[str]:
    """What is wrong or chosen in the project's config: the git `root` lands in, and its preset.
    The header prints them; the workspace counts them and lists the red ones."""
    why = repo_warning(p)
    return ([f"{WRONG} {why}"] if why else []) + preset_drift(p) + flag_warnings(p) + prover_warnings(p)


def prover_warnings(p: Project) -> list[str]:
    """A prover is a project of the workspace that checks this library out (F113): any other name proves nothing."""
    using = {other.name.lower() for other, _ in users(p)} if p.ws and p.name else set()
    return [f"{WRONG} {T('config.bad_prover', name=n, lib=p.name or p.title)}"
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
        return T("config.root_above", root=p.cfg.get("root", "."), top=top)
    return None
