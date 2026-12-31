"""A page of the plan as its author wrote it, for who has to write in it (F231)."""
from __future__ import annotations

import re

from project.tables import cells


class Page:
    """A page of the plan, changed by the rows of its tables: every other line stays as it was written."""

    def __init__(self, text: str):
        self.feed = "\r\n" if "\r\n" in text else "\n"
        self.lines = re.split(r"\r?\n", text)
        self.feeds = re.findall(r"\r?\n", text)

    def text(self) -> str:
        return "".join(line + feed for line, feed in zip(self.lines, [*self.feeds, ""]))

    def _find(self, match) -> tuple[int, int]:
        """The line of the header of the first table that matches, and the one after its last row."""
        n = 0
        while n < len(self.lines):
            end = n
            while end < len(self.lines) and self.lines[end].lstrip().startswith("|"):
                end += 1
            if end > n and match(cells(self.lines[n])):
                return n, end
            n = max(end, n) + 1
        raise LookupError

    def table(self, match, title: str, header: list[str], after=None):
        """The table, made when the page has none: under the one it comes `after`, or at the end."""
        try:
            self._find(match)
        except LookupError:
            while not after and len(self.lines) > 1 and not self.lines[-1].strip():
                del self.lines[-1], self.feeds[-1]
            at = self._find(after)[1] if after else len(self.lines)
            made = ["", f"## {title}", "", f"| {' | '.join(header)} |", "|" + "---|" * len(header)]
            for n, line in enumerate(made if self.lines[at:] else [*made, ""]):
                self._insert(at + n, line)
        return match

    def head(self, match) -> list[str]:
        return cells(self.lines[self._find(match)[0]])

    def rows(self, match) -> list[list[str]]:
        head, end = self._find(match)
        return [cells(line) for line in self.lines[head + 2:end]]

    def _insert(self, n: int, line: str) -> None:
        self.lines.insert(n, line)
        self.feeds.insert(min(n, len(self.feeds)), self.feed)

    def _row(self, match, first: str) -> int | None:
        head, end = self._find(match)
        return next((n for n in range(head + 2, end) if cells(self.lines[n])[:1] == [first]), None)

    def add(self, match, said: dict[str, str], after: str | None = None, top: bool = False) -> None:
        """A row at the end of the table; `after` the row of that name; or at the `top`."""
        head, end = self._find(match)
        at = self._row(match, after) + 1 if after else head + 2 if top else end
        self._insert(at, f"| {' | '.join(said.get(h, '') for h in cells(self.lines[head]))} |")

    def drop(self, match, first: str) -> None:
        n = self._row(match, first)
        if n is not None:
            del self.lines[n], self.feeds[min(n, len(self.feeds) - 1)]

    def set(self, match, first: str, column_: str, value: str) -> None:
        """One cell of a row, the others as they were written; a row cut short gets the cells it lacks."""
        n, at = self._row(match, first), self.head(match)
        if n is None or column_ not in at:
            return
        parts = re.split(r"(?<!\\)\|", self.lines[n])
        while len(parts) < len(at) + 2:
            parts.insert(-1, " ")
        parts[at.index(column_) + 1] = f" {value} " if value else " "
        self.lines[n] = "|".join(parts)
