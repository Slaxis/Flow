"""The next step: the one --next names and the one --auto runs, by the state of the plan, the doctor and what was proved."""
from __future__ import annotations

from step import engines
from pack import round as rounds, split, table
from release.asks import ASKED, inbox, waited_on
from health.doctor import MARK, URGENT, due, exam, level
from sources.lang import T, name as said_as, until
from project.plan import Plan
from project import yours
from project.project import Project
from project.releases import open_rows, row_of
from release.keep import has_remote, keeps, some, unkept
from release.proof import approved, changed_since, closed_by, proof_wait, test_stage
from step.settings import KEPT_FLAGS, PASS_FLAGS, flags_on, remedy_of
from project.track import BUILT, pointer, stretch


def _alert(call: dict) -> str:
    return f"{MARK[call['level']]} {T('doctor.level.' + str(call['level']))} · {T('doctor.in_alert', n=call['since'])}"


def _doctor_call(p: Project) -> dict | None:
    """What the doctor asks before anything new starts: its first remedy, once per release measured (the author's
    answer, yes or no, is the end of the question). A project that keeps `remedy: off` is asked nothing (F168)."""
    call = None if remedy_of(p)["off"] else due(examined(p))
    return None if not call or call["answer"] else call


def _doctor_hint(p: Project) -> str | None:
    call = _doctor_call(p)
    return call and T("next.doctor", alert=_alert(call), command=call["command"])


def _doctor_step(p: Project) -> dict | None:
    """The doctor's step of the automatic /flow: `auto` applies the first remedy and `semi` asks first (`ask`). An
    alert that rests only on a value the last release did not take is applied by nobody: the author answers."""
    call = _doctor_call(p)
    if not call:
        return None
    said = {"alert": _alert(call), "command": call["command"]}
    if call["stale"]:
        return _step(None, True, T("auto.remedy_old", **said), brief="doctor", kind="remedy")
    return {**_step("/flow doctor yes", False, T("auto.remedy", **said), brief="doctor", kind="remedy"),
            "ask": T("auto.remedy_first", **said)}


def _held(p: Project, text: str) -> str:
    """Urgent, the doctor holds the close of a release for the author's explicit yes (F167, where F36 braked on two
    releases in the debt). `remedy: off` lets it go (F168): the alert of the header is all that stays."""
    dose = remedy_of(p)
    return T(text) if not dose["off"] and level(p, dose["limits"], dose["horizon"]) == URGENT else ""


def _dev_hint(now: Plan, pl: dict, doing: list[str], todo: list[str], fixes: list[str]) -> tuple[str | None, str]:
    """What the features in dev ask for: the next step itself, or a note for the step that comes.
    The author tests releases, not batches (decision 0008): features in dev do not stop the work. The hand
    test comes first only when a composed release waits only for it (G4); with nothing left to build, the
    next step is to compose the release."""
    ready = [r["name"] for r in now.ready_releases()]
    if ready:
        return _ready_hint(now, ", ".join(ready), doing, todo), ""
    unfold = now.unfolding()
    if unfold and not doing and not fixes:
        return T("next.unfold", release=unfold[0], packs=_packs(unfold[1])), ""
    if not pl["dev"]:
        return None, ""
    if not doing and not todo and not now.author_holds():
        return T("next.compose", n=len(pl["dev"])), ""
    return None, T("next.dev_waiting", n=len(pl["dev"]))


def settled(now: Plan) -> Plan:
    """The plan the next step is of: without the small ideas that an approval let go (F258)."""
    return now if now.out else rounds.settled(now, approved(now))


def _left_out(now: Plan) -> str:
    return T("close.left_out", ids=", ".join(now.out)) if now.out else ""


def _tried(now: Plan) -> str:
    """What the author tries: the build of the integration branch; with none, the version."""
    return now.project.integration or f"v{now['version']}"


def _packs(ids: list[str]) -> str:
    return T("packs", n=len(ids), ids=", ".join(ids))


def _ready_hint(now: Plan, names: str, doing: list[str], todo: list[str]) -> str:
    """What a release that waits only for its test asks of the author, after what the last test said (F61)."""
    dev, v = _tried(now), now["version"]
    build = f" [{', '.join(doing)}]" if doing else ""
    wait = proof_wait(now, doing + todo)
    if wait:  # a library that names provers: what its proof waits for (F113)
        return T("next.proof_wait", wait=wait, names=names)
    return {
        "close": T("next.close", who=closed_by(now), names=names, left=_left_out(now)) + _held(now.project, "next.held"),
        "changed": T("next.changed", dev=dev, files=some(changed_since(now))),
        "test": T("next.test", dev=dev, names=names),
        "yes": T("next.yes", v=v, names=names),
        "retest": T("next.retest", dev=dev, v=v, names=names),
        "fix": T("next.fix", build=build, v=v, names=names),
    }[test_stage(now, doing + todo)]


def _publish_hint(p: Project, pl: dict) -> str | None:
    if pl["review"]:
        return T("next.pr_open", n=len(pl["review"]), ids=", ".join(pl["review"][:5]))
    if pl["built"] and p.ship == "pr":
        return T("next.pr_built", n=len(pl["built"]), ids=", ".join(pl["built"][:5]))
    return None


def _request_hint(p: Project, waiting: str = "") -> str | None:
    new = [r["key"] for r in inbox(p) if r["status"] == ASKED]
    return T("next.adopt", n=len(new), keys=", ".join(new[:5]), waiting=waiting) if new else None


def _work_hint(now: Plan, pl: dict, doing: list[str], todo: list[str], waiting: str, fixes: list[str]) -> str:
    p = now.project
    if doing:
        return T("next.doing", ids=", ".join(doing), waiting=waiting)
    if not waiting and any(i in p.hand for i in pl["doing"]):
        return T("next.hand_open", ids=", ".join(sorted(p.hand)))
    if p.limits.get("built") and len(pl["built"]) >= p.limits["built"]:
        return T("next.pile_full")
    if fixes:
        return T("next.round", ids=", ".join(fixes), waiting=waiting)
    asked = _doctor_hint(p) or _request_hint(p, waiting)  # what is underway is finished; nothing new before these
    if asked:
        return asked
    if todo:
        return T("next.feature", waiting=waiting)
    return T("next.yours", what=what) if (what := yours.said(now)) else T("next.empty")


def suggest(now: Plan) -> str:
    """The next skill, by the flow's priority: finish before starting. First what waits to be published,
    then what the features in dev ask for, then the work."""
    now = settled(now)
    p = now.project
    pl = now.piles()
    keep = _keep_step(now)
    if keep:
        return T("next.leap", run=keep["run"], why=keep["why"]) if keep["run"] else f"👉 {keep['why']}."
    publish = _publish_hint(p, pl)
    if publish:
        return publish
    leap = _leap_step(now, one=not flags_on(p)["dont-ask"])
    if leap:
        leap = _underway_first(now, leap) or leap
        return (_starts_new(now, leap) and (_doctor_hint(p) or _request_hint(p))) or \
            (T("next.leap", run=leap["run"], why=leap["why"]) if leap["run"] else f"👉 {leap['why']}.")
    doing, todo = now.underway(), now.to_build(pl["todo"])
    fixes = rounds.waiting(now)
    step, waiting = _dev_hint(now, pl, doing, todo, fixes)
    return step or _work_hint(now, pl, doing, todo, waiting, fixes)


# Why each stop of the automatic /flow exists, in everyday words, for a project with `explain: plain` or `result` (F17).
# Each is the text `explain.<kind>` of the language.
EXPLAIN = ("test", "retest", "plan", "publish", "empty", "remedy", "yours", "close", "keep")
# The cycle of the cheat sheet, and the place of each kind of step in it: with `explain: plain`, every step
# says where the author is, so the first project teaches the cycle by going round it (F18).
CYCLE = 5  # its steps are the texts `cycle.1` to `cycle.5`
PLACE = {"empty": 0, "yours": 0, "ask": 0, "plan": 0, "remedy": 0, "build": 1, "publish": 2, "test": 3, "retest": 3, "close": 4, "keep": 4}
PLACE_CLOSE = 4


def where(kind: str, run: "str | None") -> str:
    at = PLACE_CLOSE if run == "/release --close" else PLACE[kind]
    steps = [T(f"cycle.{i}") for i in range(1, CYCLE + 1)]
    path = " → ".join(f"**{c}**" if i == at else c for i, c in enumerate(steps))
    return T("cycle.where", at=at + 1, of=CYCLE, path=path)


def examined(p: Project) -> dict | None:
    """What the doctor finds here, read with the limits of the project."""
    dose = remedy_of(p)
    return exam(p, dose["limits"], dose["horizon"])


def _keep_step(now: Plan) -> dict | None:
    """A version approved and closed is kept before anything new is built on it (F256): here, with no remote; by the author's own command, with one."""
    found = unkept(now)
    if not found:
        return None
    if found["remote"]:
        return _step(None, True, T("keep.theirs", v=found["version"], stable=found["stable"]), kind="keep")
    return _step("/release --close", False, T("keep.step", v=found["version"]), kind="keep")


def _leap_step(now: Plan, one: bool = False) -> dict | None:
    """What the pointer of the release asks for (F106): the stretch up to it, all at once or only the next one; with
    the stretch built, to compose the release. None when there is no pointer, or the hand test is what comes next."""
    to, ids = pointer(now), stretch(now)
    if not to:
        return None
    if ids:
        left = T("leap.left", n=len(ids), id=to)
        if one:
            first = next((i for i in ids if now["state"][i] == "doing"), (rounds.waiting(now) or ids)[0])  # finish before starting
            return _step(f"/feature {first}", False, T("leap.next", left=left), [first], kind="build")
        started = all(now["state"][i] == "doing" for i in ids)  # its plan had the yes already
        return _step(f"/feature [{', '.join(ids)}] --dont-ask --release", False, T("leap.build", id=to), ids,
                     brief=None if started else said_as("headers", "track").lower(), kind="build")
    ids = now["track"]["ids"]
    built = [i for i in ids[:ids.index(to) + 1] if now["state"].get(i) in ("dev", "done") and i not in now["closed_in"]]
    inside = {i for r in now["releases"] for i in r["ids"]}
    waits = now.unfolding()  # composed, and one of its packs has no feature yet: the unfold is the step, not this one
    tried = now.piles()["dev"] if now.project.integration else built  # with no integration branch what is built is `done`
    if any(i not in inside for i in built) or (tried and not now.ready_releases() and not waits and not now.author_holds()):
        return _step("/feature --release" + ("" if one else " --dont-ask"), False,
                     T("leap.reached_compose", id=to), kind="build")
    return None


def _resumed(now: Plan, doing: list[str], why: str) -> dict:
    """What is underway is finished first; a pack of an open release ends with the table of it, and the last one composes it, resumed or not."""
    row = next(filter(None, (row_of(now, k) for k, v in now["all_packs"].items() if set(doing) & set(v["features"]))), None)
    last = bool(row) and _last(now, row["packs"], doing)
    return {**_step(f"/feature [{', '.join(doing)}] --dont-ask" + " --release" * last, False, why + (T("auto.and_compose") if last else ""),
                    doing, kind="build"), **({"release": row["name"]} if row else {})}


def _last(now: Plan, packs: list[str], ids: list[str]) -> bool:
    """These are all that is left of the packs of a release, and none of them waits for its features."""
    features = [now["all_packs"][k]["features"] for k in packs if k in now["all_packs"]]
    return all(features) and not any(now["state"].get(i) not in BUILT for i in now.planned(sum(features, [])) if i not in ids)


def _going(now: Plan, step: dict) -> list[str]:
    """Of what a step builds, what is underway: what was started, and what the last test asked for (F257)."""
    asked = rounds.waiting(now)
    return [i for i in step["ids"] or [] if now["state"][i] == "doing" or i in asked]


def _starts_new(now: Plan, step: dict) -> bool:
    """A request of another project comes before starting anything new, and after finishing what is underway."""
    return bool(step["ids"]) and not _going(now, step)


def _asks_first(p: Project) -> bool:
    """Something has to be answered before anything new starts: the doctor, or a request nobody adopted."""
    return bool(_doctor_call(p)) or any(r["status"] == ASKED for r in inbox(p))


def _underway_first(now: Plan, step: dict) -> dict | None:
    """With the doctor or another project waiting, a stretch that mixes what is underway with what is new is not built in one go: what is
    underway finishes, and the new ones start after the question (F167)."""
    going = _going(now, step)
    if not going or len(going) == len(step["ids"]) or not _asks_first(now.project):
        return None
    started = all(now["state"][i] == "doing" for i in going)
    return _step(f"/feature [{', '.join(going)}] --dont-ask", False, T("auto.finish_doing" if started else "auto.fix_round"), going,
                 brief=None if started else step["brief"], kind="build")


def auto_step(now: Plan, go: bool = False, typed: dict[str, bool] | None = None, effort: str | None = None,
              leap: bool = False, high: list[str] | None = None) -> dict:
    """The next step of the automatic /flow (decision 0009): the command it runs, and whether it stops
    there because what comes next is the author's (the hand test, publishing, the ideas). `brief` names
    what a build is about to start (a release, or the pack of the first priority): `auto` shows its plan
    and goes on, `semi` stops for the author's yes (`go`) first (F24, F25). `leap`: the author asked for the stretch
    now (`/leap`), so it comes before what the priority would put first."""
    now = settled(now)
    p = now.project
    typed = typed or {}
    one = p.mode == "manual" and not flags_on(p, typed, effort)["dont-ask"]
    st = _keep_step(now) or (_leap_step(now, one) if leap else None) or _auto_step(now, one)
    if st["run"] and st["run"].startswith("/feature"):
        st["run"] += _passed(p, typed, effort, high or [])
    st["ignored"] = [f"--{'' if v else 'no-'}{f}" for f, v in typed.items()
                     if f not in PASS_FLAGS and not (f == split.MAX and typed.get("subagents"))]
    ask = st.pop("ask", None)
    if p.mode == "semi":
        _wait_for_yes(st, ask, go)
    return _told(now, st)


def _told(now: Plan, st: dict) -> dict:
    """The step with what the author reads beside it: what is theirs to do, where it is in the cycle, and why it stops."""
    if st["stop"] and st["kind"] not in ("yours", "keep") and (line := yours.line(now)):
        st["yours"] = line
    if now.project.cfg.get("explain") in ("plain", "result"):
        st["where"] = where(st["kind"], st["run"])
        if st["stop"]:
            st["explain"] = T(f"explain.{st['kind']}")
    return st


def _passed(p: Project, typed: dict[str, bool], effort: str | None, high: list[str]) -> str:
    """What a build gets in its command: the effort and the stations typed for this call, the flags typed, and those on or
    off against the default. /feature reads what the project keeps by itself."""
    on = flags_on(p, engines.raised(typed, high), effort)
    most = {"subagents": f" {split.MAX}"} if typed.get(split.MAX) and typed.get("subagents") else {}
    flags = [f"{'' if on[f] else 'no-'}{f}{most.get(f, '')}" for f in PASS_FLAGS if f in typed or on[f] != KEPT_FLAGS[f][1]]
    return "".join(f" --{w}" for w in [f"effort {effort}"] * bool(effort) + flags + [f"high {name}" for name in high])


def _wait_for_yes(st: dict, ask: "str | None", go) -> None:
    """In `semi`, a step with something to run and a plan to show stops for the author's yes first: a stop with
    nothing to run asks for no yes. A remedy asks its own question where a build shows its plan. The yes may say the
    stop it was given to (`go` is `plan` or `remedy`, F168): it lifts that kind only, so a remedy that came due after
    a plan was shown is asked, never applied unseen."""
    stop = dict(kind="remedy", why=ask) if ask else dict(kind="plan", why=T("auto.plan_first"))
    if st["brief"] and st["run"] and go not in (True, stop["kind"]):
        st.update(then=st["run"], run=None, stop=True, **stop)


def next_line(now: Plan) -> str:
    """What `--next` says: the automatic step in `auto` and `semi`, the skill to run in `manual`."""
    if now.project.mode not in ("auto", "semi"):
        return suggest(now)
    st = auto_step(now)
    return T("next.auto_run", run=st["run"], why=st["why"]) if st["run"] else f"👉 {st['why']}."


def short_line(now: Plan) -> str:
    """The same, for the workspace's column (F44): up to the first explanation, which comes after a colon or, in `manual`, a ` · `."""
    with until(":" if now.project.mode in ("auto", "semi") else " · "):
        return next_line(now).removeprefix("👉 ").rstrip(".")


def _step(run, stop, why, ids=None, brief=None, kind=None) -> dict:
    return {"run": run, "stop": stop, "why": why, "ids": ids, "brief": brief, "kind": kind}


def _release_step(now: Plan, ready: list[dict], todo: list[str], doing: list[str]) -> dict:
    """A release is ready: close it when approved, else ask for the test, else build the corrections the test asked."""
    p = now.project
    v = now["version"]
    stage = test_stage(now, doing + todo)  # a correction already started is still to build (F70)
    if stage == "close":
        said = dict(who=closed_by(now), name=ready[0]["name"], left=_left_out(now))
        if has_remote(p):
            return _step("/release --close", True, T("auto.close", **said) + _held(p, "auto.held"), kind="publish")
        return _step("/release --close", True, T("auto.close_here", **said) + T("auto.and_keeps") * keeps(p) + _held(p, "auto.held"), kind="close")
    wait = proof_wait(now, doing + todo)
    if wait:  # a library that names provers waits for them, not for notes typed here (F113)
        return _step(None, True, T("auto.proof_wait", wait=wait), kind="test")
    if stage == "changed":
        return _step(None, True, T("auto.changed", dev=_tried(now), files=some(changed_since(now))), kind="test")
    if stage == "test":
        return _step(None, True, T("auto.test", dev=_tried(now)), kind="test")
    if stage == "yes":
        return _step(None, True, T("auto.yes", v=v, name=ready[0]["name"]), kind="test")
    if stage == "retest":
        return _step(None, True, T("auto.retest", v=v), kind="retest")
    if doing:  # finished first, also with another correction to do (F124)
        return _resumed(now, doing, T("auto.fix_doing", v=v, name=ready[0]["name"]))
    return _step(f"/feature {T('auto.first_pack')} --dont-ask", False,
                 T("auto.fix_pack", v=v, name=ready[0]["name"]), brief="pack", kind="build")


def _pack_step(now: Plan, todo: list[str], only: list[str] | None = None) -> dict:
    """One pack per call, the one the table of the release marks (F233); the last pack left also composes the release. `brief`
    is what starts: the release, or the next line of its table. `release` is whose table the report shows. `only`: what may be
    built now, while the rest waits for the doctor."""
    for r in now["releases"]:
        left = [(k, [f for f in fs if f in (only or todo)]) for k, fs in r["packs"]]
        left = [(k, ids) for k, ids in left if ids]
        if not left:
            continue
        k, ids = _marked(now, r, left)
        last = _last(now, [p for p, _ in r["packs"]], ids)
        fresh = all(now["state"].get(f, "todo") == "todo" for f in r["ids"])
        others = sum(any(f in todo for f in fs) for other, fs in r["packs"] if other != k)
        after = T("auto.packs_after", n=others) if others else ""
        starts = all(now["state"].get(f, "todo") == "todo" for f in dict(r["packs"])[k]) or test_stage(now, todo) == "fix"  # a round of fixes asks too
        return {**_step(f"/feature [{', '.join(ids)}] --dont-ask" + (" --release" if last else ""), False,
                        T("auto.build_pack", pack=k, release=r["name"]) + (T("auto.and_compose") if last else after),
                        ids, brief=r["name"] if fresh else k if starts else None, kind="build"), "release": r["name"]}
    if only:
        return _step(f"/feature [{', '.join(only)}] --dont-ask --release", False, T("auto.fix_round"), only, brief="pack", kind="build")
    return _step(f"/feature {T('auto.first_pack')} --dont-ask --release", False, T("auto.build_first_pack"), brief="pack",
                 kind="build")


def _marked(now: Plan, release: dict, left: list[tuple[str, list[str]]]) -> tuple[str, list[str]]:
    """The pack the table marks as next, so what runs is what the author saw; with none marked, the first in the release's order."""
    row = next((r for r in open_rows(now) if r["name"] == release["name"] and set(r["packs"]) & {k for k, _ in left}), None)
    coming = [line["id"] for line in table.lines(now.project, now, row, waited_on(now)) if line["state"] == "next"] if row else []
    return next(((k, ids) for k, ids in left if k in coming), left[0])


def _track_step(now: Plan, one: bool, asked: dict | None) -> dict | None:
    """What the pointer asks for; anything new waits for the doctor and for what another project `asked`."""
    leap = _leap_step(now, one)
    leap = leap and (_underway_first(now, leap) or leap)
    return (leap and _starts_new(now, leap) and (_doctor_step(now.project) or asked)) or leap


def _fix_step(now: Plan, todo: list[str]) -> dict | None:
    """The pack of what the last test asked for (F257); with the doctor or another project waiting, only that of it."""
    fixes = rounds.waiting(now)
    return _pack_step(now, todo, fixes if _asks_first(now.project) or not any(r["ids"] for r in now["releases"]) else None) if fixes else None


def _auto_step(now: Plan, one: bool = False) -> dict:
    """The next step, by the flow's priority: publish, the ready release, what is underway, the requests,
    the next pack, the release of what is in dev. The pointer of the release comes before a planned one (F106)."""
    p = now.project
    pl = now.piles()
    if pl["review"] or (pl["built"] and p.ship == "pr"):
        return _step("/pr", True, T("auto.prs_ready"), kind="publish")
    asked = _step("/roadmap --dont-ask", False, T("auto.adopt"), kind="ask") \
        if any(r["status"] == ASKED for r in inbox(p)) else None
    first = _track_step(now, one, asked)
    if first:
        return first
    todo, doing = now.to_build(pl["todo"]), now.underway()
    ready = now.ready_releases()
    if ready:
        return _release_step(now, ready, todo, doing)
    if doing:
        return _resumed(now, doing, T("auto.finish_doing"))
    fixes = _fix_step(now, todo)
    if fixes:
        return fixes
    unfold = now.unfolding()
    if unfold:
        return _step(None, True, T("auto.unfold", packs=_packs(unfold[1]), release=unfold[0]), kind="empty")
    remedy = _doctor_step(p) if asked or todo or not pl["dev"] else None  # what is in dev is composed first
    if remedy or asked:
        return remedy or asked
    if todo:
        return _pack_step(now, todo)
    if pl["dev"] and not now.author_holds():
        return _step("/feature --release --dont-ask", False, T("auto.compose_dev", n=len(pl["dev"])),
                     kind="build")
    return _nothing_to_build(now)


def _nothing_to_build(now: Plan) -> dict:
    """What is left is the author's: something only they can finish, or the ideas."""
    if what := yours.said(now):
        return _step(None, True, T("auto.yours", what=what), kind="yours")
    return _step(None, True, T("auto.empty"), kind="empty")
