"""The file of the ledger, for scoreboard.py and whoever reads a batch: a line kept, the lines read back, and the ones it
cannot read said. It knows nothing of what the numbers mean."""
from __future__ import annotations

from ledger.energy import weighed
from sources.gitwatch import keep_out_of_git
from sources.lang import T, key_of
from sources.lines import append_line, read_lines

# What a batch keeps of its hostile reviews (F52): the bugs with a red test in what the batch wrote, those that were
# there before it, those already on the list that came back (F88), the hypotheses, the design questions, the findings
# the author accepted, the items it put in the plan (F144), and what they cost.
REVIEWED = ("bugs", "old", "known", "hypotheses", "questions", "accepted", "items", "tokens")


def keep_line(p, line: dict) -> dict:
    """One more line of the ledger, which never enters git."""
    path = p.home / p.cfg.get("ledger", ".claude/flow-ledger.jsonl")
    append_line(path, line)
    keep_out_of_git(path)
    return line


def ledger_lines(p) -> list[dict]:
    return read_ledger(p)[0]


# The counts of a hand test, which are summed over the lines: one that is no number would stop every header.
COUNTED = ("approve", "expand", "correct", "demand", "fixed", "conflicts")


def _well_counted(line: dict) -> bool:
    """Whether what the commands count is a number: the counts of any line, and by its kind the fates and the score of a hand test
    (F135), or the reviews of a batch (F242)."""
    if not (isinstance(case := line.get("case", {}), dict) and _texts(case.values())):  # F234: what was played in a hand test, name by name
        return False
    notes = line.get("kind") == "notes"
    counts = line.get("fates" if notes else "hostile") or {}
    return isinstance(counts, dict) and _numbers([*(line.get(k, 0) for k in COUNTED), *counts.values()]) and (not notes or _well_noted(line))


def _well_noted(line: dict) -> bool:
    """Of a hand test, its score, and the names of its round and of its ideas."""
    return _numbers([line.get("notes", 0), line.get("satisfaction") or 0]) and isinstance(line.get("ideas") or {}, dict) \
        and isinstance(named := line.get("round") or [], list) and _texts(named)


def _numbers(found) -> bool:
    return all(isinstance(n, (int, float)) for n in found)


def _texts(found) -> bool:
    return all(isinstance(v, str) for v in found)


def read_ledger(p) -> tuple[list[dict], list[int]]:
    """The lines of the ledger, and the numbers of those nobody can read (F135): one with a count that is no number too."""
    out, unread = read_lines(p.home / p.cfg.get("ledger", ".claude/flow-ledger.jsonl"), _well_counted)
    for found in out:
        if isinstance(found.get("cost"), dict):
            found["cost"] = weighed(found["cost"])
        if isinstance(found.get("fates"), dict):
            found["fates"] = by_key("fates", found["fates"])  # a line written before T80 names them in Portuguese
    return out, unread


def unread_line(p) -> str | None:
    """What the header says of the lines of the ledger that were left out."""
    unread = read_ledger(p)[1]
    if not unread:
        return None
    return "- ⚠️ " + T("header.unread", n=len(unread), which=", ".join(map(str, unread[:5])) + ("…" if unread[5:] else ""),
                      path=p.cfg.get("ledger", ".claude/flow-ledger.jsonl"))


def by_key(group: str, found: dict) -> dict:
    """A count by name as a count by key: a name of any language, or the key itself; one nobody knows stays."""
    out: dict = {}
    for name, n in found.items():
        key = key_of(group, str(name)) or name
        out[key] = out.get(key, 0) + n if isinstance(n, int) and isinstance(out.get(key, 0), int) else n
    return out
