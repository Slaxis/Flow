"""The tables of the plan files: the rows of a markdown table, and the column a header names in any language."""
from __future__ import annotations

import re

from sources.lang import names


def cells(line: str) -> list[str]:
    return [p.strip() for p in re.split(r"(?<!\\)\|", line.strip())[1:-1]]


def tables(text: str) -> list[tuple[list[str], list[list[str]]]]:
    found, header, rows = [], None, []
    for line in text.splitlines() + [""]:
        if line.lstrip().startswith("|"):
            row = cells(line)
            if header is None:
                header = row
            elif row and all(c and set(c) <= set("-: ") for c in row):
                continue
            else:
                rows.append(row)
        elif header is not None:
            found.append((header, rows))
            header, rows = None, []
    return found


def state_column(header: list[str]) -> int | None:
    for name in names("headers", "state"):
        if name in header:
            return header.index(name)
    return None


def column(header: list[str], *names: str) -> int | None:
    return next((header.index(n) for n in names if n in header), None)
