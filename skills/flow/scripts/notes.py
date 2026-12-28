"""The loose notes (F212): what the author jots while Flow works, kept word for word until a triage takes them. They stay
on this machine, touch neither the plan nor the satisfaction, and the file only grows: a triage appends the ids it took,
so a note that arrives meanwhile goes on waiting."""
import datetime as dt
import uuid

from pathlib import Path

from lang import T
from lines import append_line, read_lines

FILE = ".claude/flow-notes/notes.jsonl"


def _good(line: dict) -> bool:
    if "taken" in line:
        return isinstance(line["taken"], list)
    return all(isinstance(line.get(k), str) for k in ("id", "at", "version", "text"))


def waiting(p) -> list[dict]:
    lines, _ = read_lines(p.home / FILE, _good)
    taken = [i for line in lines for i in line.get("taken", [])]
    return [line for line in lines if "taken" not in line and line["id"] not in taken]


def _hide(folder: Path) -> None:
    """The folder ignores itself, before the first note is in it: the .gitignore nearest a file wins over every other, on
    any branch, and no file of the repo changes, so a build underway sees nothing."""
    mark = folder / ".gitignore"
    if not mark.is_file():
        folder.mkdir(parents=True, exist_ok=True)
        mark.write_text("*\n", encoding="utf-8")


def keep_note(p, version: str, raw: bytes) -> None:
    """The text comes in bytes, by the standard input: no shell reads it, and it is kept as typed."""
    text = raw.decode("utf-8").removeprefix("\ufeff").replace("\r\n", "\n").removesuffix("\n")
    if not text.strip():
        raise ValueError(T("note.empty"))
    _hide((p.home / FILE).parent)
    append_line(p.home / FILE, {"id": uuid.uuid4().hex[:8], "at": dt.datetime.now().astimezone().isoformat(timespec="seconds"),
                                "version": version, "text": text})


def named(p, typed: str) -> list[str]:
    """The ids of `--loose`; one that is not waiting is refused."""
    ids = [w.strip() for w in typed.split(",") if w.strip()]
    here = {n["id"] for n in waiting(p)}
    for i in ids:
        if i not in here:
            raise ValueError(f"--loose {i}: no note waiting has that id")
    return ids


def take(p, ids: list[str]) -> None:
    if ids:
        append_line(p.home / FILE, {"taken": ids})


def note_lines(p) -> list[str]:
    """What the header says: how many wait, and the lines that could not be read."""
    n = len(waiting(p))
    return ([f"📝 {T('note.waiting', n=n)}"] if n else []) + _unread(p)


def _unread(p) -> list[str]:
    unread = read_lines(p.home / FILE, _good)[1]
    return ["", "- ⚠️ " + T("note.unread", n=len(unread), which=", ".join(map(str, unread)), path=FILE)] if unread else []


def note_table(p) -> list[str]:
    found = waiting(p)
    return [f"📝 {T('note.waiting', n=len(found)) if found else T('note.none')}",
            *(f"- {n['at'][:16].replace('T', ' ')} · v{n['version']} · " + n["text"].replace("\n", "\n  ") for n in found), *_unread(p)]
