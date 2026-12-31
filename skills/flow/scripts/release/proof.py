"""What proves a version: the hand tests of the author, and of who uses a library, read from the plan and the ledger. A
release closes by what this file answers."""
from __future__ import annotations

from ledger.energy import moment
from sources.lang import T
from ledger.ledger import ledger_lines
from project.plan import Plan
from project.project import Project
from project.version import version, versions_proved
from release.rc import ASKED_FIX, MOVED_ON, NO_RC, PROVEN, prover_test
from health.satisfaction import _vkey, to_correct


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
        return T("closed.provers", tag=pv["tag"], provers=", ".join(now.project.provers))
    return T("closed.author", v=now["version"])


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
        return T("wait.no_rc", who=who, v=v, dev=dev)
    if pv["state"] == MOVED_ON:
        return T("wait.moved_on", dev=dev, tag=pv["tag"], provers=", ".join(now.project.provers))
    if pv["state"] == ASKED_FIX:
        asked = ", ".join(f"{r['name']}:{i}" for r in pv["rows"] for i in r["requests"])
        return T("wait.asked", tag=pv["tag"], asked=asked)
    return T("wait.proof", tag=pv["tag"], who=who)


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
