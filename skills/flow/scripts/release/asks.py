"""What the projects of a workspace ask of one another (contract, section 10): where each request stands, read from both plans."""
from __future__ import annotations

import re

from sources.gitwatch import git
from sources.lang import T
from project.plan import Plan
from project.project import Project
from project.workspace import Workspace
from release.rc import holds, move_lines, proof, tally

ASKED, ADOPTED, DELIVERED, IN_USE, LOST = "asked", "adopted", "delivered", "in use", "unknown"
REQ_ICON = {ASKED: "🆕", ADOPTED: "🔨", DELIVERED: "📬", IN_USE: "✅", LOST: "🔴"}


def why_missing(ws: Workspace, name: str) -> str:
    """Why a project asked has no plan to read (F45): the workspace does not name it, its folder does not
    exist, or the folder has no Flow yet."""
    path = next((v for n, v in ws.projects.items() if n.lower() == name.lower()), None)
    if path is None:
        return T("ws.not_project", name=name)
    if not path.is_dir():
        return T("ws.no_folder", name=name)
    return T("ws.no_flow", name=name)


def request_status(asker: Project, req: dict, cache: dict | None = None) -> dict:
    """Where a request stands, read from the plan of the project asked and from the asker's checkout."""
    out = {**req, "from": asker.name, "key": f"{asker.name}:{req['id']}", "status": LOST, "note": ""}
    target = Project.named(asker.ws, req["to"]) if asker.ws and asker.name else None
    if target is None:
        out["note"] = why_missing(asker.ws, req["to"]) if asker.ws and asker.name else T("req.no_workspace")
        return out
    cache = cache if cache is not None else {}
    theirs = cache.get(target.home) or cache.setdefault(target.home, Plan.load(target))
    item = theirs["origins"].get(out["key"].lower())
    if item is None:
        out.update(status=ASKED, note=T("req.unadopted"))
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
            out.update(status=IN_USE, note=T("req.in_use", item=item, version=ver, path=path))
        else:
            out["note"] = T("req.update", item=item, version=ver, path=path)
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
        other = Project.named(p.ws, name)
        if other is None or other.home == p.home:
            continue
        theirs = cache.get(other.home) or cache.setdefault(other.home, Plan.load(other))
        for r in theirs["requests"]:
            if not r["closed"] and r["to"] == p.name.lower():
                out.append({**request_status(other, r, cache), "title": other.title})
    return out


def request_table(rows: list[dict], who: str) -> list[str]:
    head = T("req.from") if who == "from" else T("req.to")
    out = [T("req.columns", head=head), "|---|---|---|---|---|"]
    for r in rows:
        name = r.get("title", r["from"]) if who == "from" else r["to"]
        key = r["key"] if who == "from" else r["id"]
        out.append(f"| {key} | {name} | {r['text']} | {r['waits']} | {REQ_ICON[r['status']]} {r['note']} |")
    return out


def request_lines(now: Plan) -> list[str]:
    p = now.project
    out = []
    new = [r["key"] for r in inbox(p) if r["status"] == ASKED]
    if new:
        out.append(T("req.unadopted_line", keys=", ".join(new)))
    for r in own_requests(now):
        if r["status"] in (DELIVERED, IN_USE, LOST):
            out.append(f"- {REQ_ICON[r['status']]} {r['id']} → {r['to']}: {r['note']}")
    pr = proof(p)
    if pr:
        out.append(T("rc.proof_line", tag=pr["tag"], tally=tally(pr)))
    return out + move_lines(now)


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


def waited_on(now: Plan) -> dict:
    """The requests still open: the project asked, and the features that wait for each."""
    return {r["id"]: (r["to"], re.findall(r"\b[A-Z]+\d+[a-z]?\b", r["waits"])) for r in own_requests(now) if r["status"] != IN_USE}
