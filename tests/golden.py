"""Recorded outputs: the files of tests/golden, against which a test compares what the code prints now.
A change on purpose records them again: FLOW_REGOLD=1 python -m unittest discover -s tests."""
import os
from pathlib import Path

DIR = Path(__file__).resolve().parent / "golden"
REGOLD = bool(os.environ.get("FLOW_REGOLD"))
HOW = "if it was on purpose, record it again with FLOW_REGOLD=1"


def path(name: str) -> Path:
    return DIR / name


def record(name: str, text: str) -> None:
    p = path(name)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8", newline="\n")


def read(name: str) -> str | None:
    p = path(name)
    return p.read_text(encoding="utf-8") if p.is_file() else None


def check(test, name: str, text: str) -> None:
    """text is the recorded output of name; with FLOW_REGOLD, it becomes it."""
    if REGOLD:
        record(name, text)
        return
    recorded = read(name)
    test.assertIsNotNone(recorded, f"{name} is not recorded: record it with FLOW_REGOLD=1")
    test.assertEqual(text, recorded, f"{name} changed: {HOW}")
