"""The plan of a project, read from the roadmap and the checklist, and the states written back."""
from __future__ import annotations

import re
from copy import copy

from project import yours
from project.project import DEFAULTS, Project
from project.tables import cells, column, state_column, tables
from project.version import project_version, version
from sources.lang import names

PACK = re.compile(r"^P\d+$")
RELEASE_ID = re.compile(r"L[1-9][0-9]*")
STATES = ["todo", "doing", "built", "review", "dev", "done"]
REQUEST = re.compile(r"^R\d+$")
STORY = {"icon": "icon", "what": "told", "first": "order", "end": "end", "test": "by_hand"}  # a field of a story → its column
ORIGIN = re.compile(r"(?<![\w-])([\w-]+):(R\d+)\b")


def _order(i: str) -> tuple[str, int, str]:
    m = re.match(r"([A-Z]+)(\d+)(.*)", i)
    return (m[1], int(m[2]), m[3]) if m else (i, 0, "")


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
            if r[0] in road["packs"]:
                road["twice"].append(r[0])
            feats = [x.strip() for x in r[fc].split(",") if x.strip()] if len(r) > fc else []
            rel = r[rc] if rc is not None and len(r) > rc else ""
            road["packs"][r[0]] = {"name": r[1] if len(r) > 1 else "", "features": feats, "release": rel}


def _read_releases(p: Project, header: list[str], rows: list[list[str]], road: dict) -> None:
    at = column(header, "Id")
    for r in rows:
        if r and r[0]:
            k = r[at].strip("`* ").upper() if at is not None and len(r) > at else ""
            ps = [x.upper() if PACK.match(x.upper()) else x for x in map(str.strip, r[1].split(",")) if x] if len(r) > 1 else []
            road["releases"].append({"name": r[0], "packs": ps, "sees": r[2] if len(r) > 2 and at != 2 else "", "id": k if RELEASE_ID.fullmatch(k) else ""})


def _read_stories(p: Project, header: list[str], rows: list[list[str]], road: dict) -> None:
    """What each pack of a cut tells (F231): one row for each, by the names of the columns in any language."""
    at = {key: column(header, *names("headers", said)) for key, said in STORY.items()}
    for r in rows:
        if r and PACK.match(r[0]):
            road["stories"][r[0]] = {key: r[n] if n is not None and len(r) > n else "" for key, n in at.items()}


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
    (lambda h: h[:1] == ["Pack"] and column(h, *names("headers", "end")) is not None, _read_stories),
    (lambda h: len(h) > 1 and h[0] in names("headers", "pointer") and h[1] in names("headers", "track"), _read_track),
]


def read_road(p: Project, text: str) -> dict:
    """What a roadmap says, from its text."""
    road = {"items": {}, "closed_in": {}, "origins": {}, "requests": [], "packs": {}, "releases": [], "stories": {}, "twice": []}
    for header, rows in tables(text):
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


def is_open(name: str) -> bool:
    """A release takes a number when it closes; `Later` is none."""
    return not is_closed(name) and name.lower() not in {n.lower() for n in names("headers", "later")}


def is_closed(name: str) -> bool:
    """`Later` is neither open nor closed."""
    return bool(version(name.split(" ")[0]))


def _in_turn(releases: list[dict], packs: dict, state: dict, track: list[str], hands: dict) -> list[dict]:
    """The releases in the order they will be built (F271): by the first feature each still has to build on the track. The others, built
    or off the track, come after, in the order of the roadmap, which is also the order of a plan with no track."""
    at = {i: n for n, i in reversed(list(enumerate(track))) if state.get(i) in ("todo", "doing") and i not in hands}
    first = lambda r: min((at[f] for k in r["packs"] for f in packs.get(k, {}).get("features", []) if f in at), default=len(track))
    return sorted(releases, key=lambda r: first(r) if is_open(r["name"]) else len(track))


def _open_releases(releases: list[dict], packs: dict, state: dict, hands: dict) -> list[dict]:
    """Each with what it has to build: what only the author can finish holds no release."""
    out = []
    for r in releases:
        if not is_open(r["name"]):
            continue
        feats = [f for k in r["packs"] for f in packs.get(k, {}).get("features", []) if f not in hands]
        if feats or any(k in packs for k in r["packs"]):  # one whose packs all wait to be unfolded is open too (F210)
            out.append({**({"id": r["id"]} if r.get("id") else {}), "name": r["name"], "features": len(feats), "ids": feats, "sees": r.get("sees", ""),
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
        self.rows: list[dict] = []  # the releases as they are written, one with no pack yet included
        self.stories: dict[str, dict] = {}  # what each pack of a cut tells
        self.twice: list[str] = []  # the ids of pack that two rows write
        self.out: list[str] = []  # what this copy goes without

    @classmethod
    def load(cls, project: Project, rev: str | None = None) -> "Plan":
        """At a revision, or in the working tree."""
        road = read_road(project, project.read("roadmap", rev))
        states, proofs, names, deps = _read_checklist(project, rev)
        hands = yours.of(deps, project.hand)  # only the author's word finishes one, which takes the mark out (F259)
        state = {i: "todo" if i in hands else "done" if i in road["closed_in"] else states.get(i, "todo") for i in road["items"]}
        road["releases"] = _in_turn(road["releases"], road["packs"], state, road.get("track", {}).get("ids", []), hands)
        plan = cls(project, {
            "version": project_version(project.read("version", rev)),
            "state": dict(sorted(state.items(), key=lambda kv: _order(kv[0]))),
            **_lists(project, state, road["packs"]),
            "releases": _open_releases(road["releases"], road["packs"], state, hands),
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
        plan.rows, plan.stories, plan.twice = road["releases"], road["stories"], road["twice"]
        return plan

    def without(self, ids: list[str]) -> "Plan":
        """A copy with these features in no pack, no release and no track, as when they wait for the next plan."""
        plan, keep = copy(self), lambda found: [i for i in found if i not in ids]
        packs = {k: {**v, "features": keep(v["features"])} for k, v in self["all_packs"].items() if not v["features"] or keep(v["features"])}
        plan.rows = [{**r, "packs": [k for k in r["packs"] if k in packs or k not in self["all_packs"]]} for r in self.rows]
        plan.update(state={i: s for i, s in self["state"].items() if i not in ids}, all_packs=packs,
                    releases=_open_releases(plan.rows, packs, self["state"], self.yours))
        if "track" in self:
            plan["track"] = {**self["track"], "ids": keep(self["track"]["ids"])}
        plan.out = ids
        return plan

    def piles(self) -> dict[str, list[str]]:
        out = {s: [] for s in STATES}
        for i, s in self["state"].items():
            out[s].append(i)
        return out

    def planned(self, ids: list[str]) -> list[str]:
        """The ids that are planned work: the hand-test items are the author's test, and what only the author can finish nobody builds."""
        return [i for i in ids if i not in self.project.hand and i not in self.yours]

    @property
    def yours(self) -> dict[str, str]:
        """What only the author can finish, each with what it waits for."""
        return yours.of(self.get("deps", {}), self.project.hand)

    def to_build(self, ids: list[str]) -> list[str]:
        """Of the planned work, what waits for nothing that only the author can do."""
        behind = yours.behind(self) if self.yours else set()
        return [i for i in self.planned(ids) if i not in behind]

    def author_holds(self) -> bool:
        """A feature of an open release waits for what only the author can do."""
        return bool(self.yours) and any(yours.behind(self) & set(r["ids"]) for r in self["releases"])

    def ready_releases(self) -> list[dict]:
        """The open releases whose features are all built: they wait for the hand test. A pack with
        no feature yet (an unfold underway) is work nobody built: its release is not ready (F70)."""
        return [r for r in self["releases"] if self._built(r) and not self.to_unfold(r)]

    def _built(self, r: dict) -> bool:
        """Everything a release has is in dev, and not all done; with no integration branch what is built is `done`, and no version closed it (F241)."""
        waits = r["features"] > r["done"] if self.project.integration else any(i not in self["closed_in"] for i in r["ids"])
        return r["dev"] == r["features"] and waits

    @staticmethod
    def to_unfold(release: dict) -> list[str]:
        """The packs of a release that have no feature yet."""
        return [k for k, features in release.get("packs", []) if not features]

    def unfolding(self) -> tuple[str, list[str]] | None:
        """The release that only waits for a pack to be unfolded: everything it has is in dev; or it has nothing yet, and no release
        before it has anything left to build (F210)."""
        left = False
        for r in self["releases"]:
            if self.to_unfold(r) and (self._built(r) or not r["features"] and not left):
                return r["name"], self.to_unfold(r)
            left = left or r["dev"] < r["features"]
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
