"""The versions a text names: of a project, of a release, of the proof of a hand test."""
from __future__ import annotations

import re

VERSION = re.compile(r"(\d+)\.(\d+)\.(\d+)")
VERSION_NAMED = re.compile(r"(?<!\d)(?<!\d\.)" + VERSION.pattern + r"(?!\.?\d)")  # not a piece of 0.2.0.1


def version(text: str) -> tuple[int, int, int] | None:
    m = VERSION.search(text or "")
    return (int(m[1]), int(m[2]), int(m[3])) if m else None


def versions_in(text: str) -> set[tuple[int, int, int]]:
    """Every version a text of the author names, with a `v` or not, also at the end of a sentence (F61)."""
    return {tuple(map(int, m)) for m in VERSION_NAMED.findall(text or "")}


STARTS_WITH_VERSION = re.compile(r"\W*v?" + VERSION.pattern + r"(?!\.?\d)")


def versions_proved(proof: str) -> set[tuple[int, int, int]]:
    """The versions the proof of the hand-test item proves. Its entries are separated by `;`, each one
    `date · version · what was used · the author's words`: an entry proves the version it starts with, the one its
    first or second field opens with, not one its words mention (F77). So a `;` inside the words proves nothing: what
    follows it does not open with a version. A proof with no `·` at all is free text, read as a person writes it."""
    proof = proof or ""
    if "·" not in proof:
        return versions_in(proof)
    heads = (STARTS_WITH_VERSION.match(field) for entry in proof.split(";") for field in entry.split("·")[:2])
    return {tuple(map(int, m.groups())) for m in heads if m}


def project_version(text: str) -> str:
    for pattern in (r'config/version\s*=\s*"([^"]+)"', r'(?m)^version\s*=\s*"([^"]+)"', r'"version"\s*:\s*"([^"]+)"'):
        m = re.search(pattern, text)
        if m and version(m[1]):
            return ".".join(map(str, version(m[1])))
    v = version(text)
    return ".".join(map(str, v)) if v else "0.0.0"
