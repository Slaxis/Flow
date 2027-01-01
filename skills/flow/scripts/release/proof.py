"""What proves a version: the hand tests of the author, and of who uses a library, read from the plan and the ledger. A
release closes by what this file answers."""
from __future__ import annotations

from ledger.energy import moment
from sources.lang import T
from ledger.ledger import ledger_lines
from project.plan import Plan
from project.project import Project
from project.version import version, versions_proved
from release.rc import ASKED_FIX, MOVED_ON, NO_RC, PROVEN, changed_code, proven_rc, prover_test
from sources.gitwatch import git
from health.satisfaction import _vkey, to_correct


def hand_tests(p: Project, version: str) -> list[dict]:
    return [l for l in ledger_lines(p) if l.get("kind") == "notes"
            and _vkey(l.get("version")) == _vkey(version)]


def own_test(now: Plan, v: str | None = None) -> bool:
    """The author's hand test of a version, the one dev is at when none is said, is recorded: its notes line in the ledger (F20), or
    the version named in the proof of the hand-test item."""
    p = now.project
    v = v or now["version"]
    if hand_tests(p, v):
        return True
    return any(version(v) in versions_proved(t) for t in now.get("hand_proofs", {}).values())


def own_word(now: Plan, v: str) -> bool:
    """The author's own test is what closed a version already closed (F256): their last notes left nothing to correct, and the close was their word when those
    did not say that they approve. With no notes, the proof of the hand-test item; or nothing at all, where no prover had to speak."""
    lines = hand_tests(now.project, v)
    return to_correct(lines[-1]) == 0 if lines else not now.project.provers or own_test(now, v)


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
    return _rc_answers(now, now["version"], pv.get("cut"))


def _rc_answers(now: Plan, v: str, cut: str | None) -> bool:
    """A proven rc closes over the author's own notes: they left nothing to correct, or it was cut after them."""
    lines = hand_tests(now.project, v)
    return not lines or to_correct(lines[-1]) == 0 or _after(cut, lines[-1].get("at"))


def proven_commit(now: Plan, v: str) -> str | None:
    """The commit of the rc that approved a version, by the rule of `approved`, also after the work went on (F256)."""
    sha = proven_rc(now.project, v)
    return sha if sha and _rc_answers(now, v, git(now.project.root, "log", "-1", "--format=%cI", sha)) else None


def changed_since(now: Plan) -> list[str]:
    """The code that changed after the author approved the version dev is at, when the notes keep the commit they were typed at: it was not tested."""
    p = now.project
    lines = hand_tests(p, now["version"]) if own_approval(now) and (proved(now) or {}).get("state") != PROVEN else []
    if not lines or not lines[-1].get("head"):
        return []
    dev = f"refs/heads/{p.integration}"
    return changed_code(p, lines[-1]["head"], dev if p.integration and git(p.root, "rev-parse", "-q", "--verify", dev) else "HEAD") or []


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
    approved, `changed` when it did and the code is another since (F256), `test` when there was none, `yes` when it asked no correction and did not say it approves, then
    `fix` while there is work to build and `retest` when there is none."""
    if approved(now):
        return "changed" if changed_since(now) else "close"
    if not tested(now):
        return "test"
    lines = hand_tests(now.project, now["version"])
    if lines and to_correct(lines[-1]) == 0 and (proved(now) or {}).get("state") != ASKED_FIX:
        return "yes"
    return "fix" if work else "retest"
