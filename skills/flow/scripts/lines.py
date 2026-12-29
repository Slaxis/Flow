"""The files of one JSON object per line that Flow keeps in a project, the ledger and the loose notes: each line stands
alone, because the file may have been edited by hand (F135)."""
import codecs
import json
from pathlib import Path


def hide(folder: Path) -> None:
    """A folder Flow keeps in a project ignores itself, before the first file is in it: the .gitignore nearest a file wins over
    every other, on any branch, and no file of the repo changes, so a build underway sees nothing."""
    mark = folder / ".gitignore"
    if not mark.is_file():
        folder.mkdir(parents=True, exist_ok=True)
        mark.write_text("*\n", encoding="utf-8")


def append_line(path: Path, line: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    glued = path.is_file() and path.stat().st_size and not path.read_bytes().endswith((b"\n", b"\r"))
    with path.open("a", encoding="utf-8") as f:
        # an editor may have saved it with no line break at the end: the new line would be lost with the last one (F135)
        f.write(("\n" if glued else "") + json.dumps(line, ensure_ascii=False, default=int) + "\n")


def read_lines(path: Path, good=lambda found: True) -> tuple[list[dict], list[int]]:
    """The lines, and the numbers of those nobody can read: in another encoding, cut in half, that are no object, or
    that `good` refuses. They are left out, and the header says which; the file is never changed by reading it."""
    if not path.is_file():
        return [], []
    raw = path.read_bytes().removeprefix(codecs.BOM_UTF8).replace(b"\r\n", b"\n").replace(b"\r", b"\n")
    out, unread = [], []
    for n, line in enumerate(raw.split(b"\n"), 1):
        if not line.strip(b" \t\0"):
            continue
        try:
            found = json.loads(line.decode("utf-8"))
        except ValueError:  # not UTF-8, or not JSON
            found = None
        if isinstance(found, dict) and good(found):
            out.append(found)
        else:
            unread.append(n)
    return out, unread
