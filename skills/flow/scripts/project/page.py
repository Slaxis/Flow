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

    def _tables(self, match) -> list[tuple[int, list[int]]]:
        """Each table that matches, as the plan reads them: the line of its header and the lines of its rows."""
        out, n = [], 0
        while n < len(self.lines):
            end = n
            while end < len(self.lines) and self.lines[end].lstrip().startswith("|"):
                end += 1
            if end > n and match(cells(self.lines[n])):
                out.append((n, [m for m in range(n + 1, end) if not self._rule(m)]))
            n = max(end, n) + 1
        return out

    def _rule(self, n: int) -> bool:
        """The line under a header."""
        row = cells(self.lines[n])
        return bool(row) and all(c and set(c) <= set("-: ") for c in row)

    def table(self, match, title: str, header: list[str], after=None):
        """The table, made when the page has none: under the one it comes `after`, or at the end."""
        if not self._tables(match):
            while not after and len(self.lines) > 1 and not self.lines[-1].strip():
                del self.lines[-1], self.feeds[-1]
            at = self._end(after) if after else len(self.lines)
            made = ["", f"## {title}", "", f"| {' | '.join(header)} |", "|" + "---|" * len(header)]
            for n, line in enumerate(made if self.lines[at:] else [*made, ""]):
                self._insert(at + n, line)
        return match

    def head(self, match) -> list[str]:
        return cells(self.lines[self._tables(match)[0][0]])

    def rows(self, match) -> list[dict[str, str]]:
        """The rows of every table of the kind, each by the names of its columns."""
        return [row for _, row in self._rows(match)]

    def _rows(self, match) -> list[tuple[int, dict[str, str]]]:
        return [(n, self._named(cells(self.lines[head]), cells(self.lines[n]))) for head, lines in self._tables(match) for n in lines]

    @staticmethod
    def _named(head: list[str], row: list[str]) -> dict[str, str]:
        return {**dict.fromkeys(head, ""), **dict(zip(head, row))}

    def _end(self, match) -> int:
        """The line after the first table, where a row more goes."""
        head, lines = self._tables(match)[0]
        return max([head, *lines, *([head + 1] if head + 1 < len(self.lines) and self._rule(head + 1) else [])]) + 1

    def _insert(self, n: int, line: str) -> None:
        self.lines.insert(n, line)
        self.feeds.insert(min(n, len(self.feeds)), self.feed)

    def add(self, match, said: dict[str, str], after=None) -> None:
        """A row at the end of the first table; with `after`, under the last row it is true of, or at the top."""
        at = self._end(match)
        if after:
            under = [n for n, row in self._rows(match) if after(row)]
            head = self._tables(match)[0][0]
            at = under[-1] + 1 if under else head + 1 + self._rule(head + 1)
        head = max(n for n, _ in self._tables(match) if n < at)
        self._insert(at, f"| {' | '.join(said.get(h, '') for h in cells(self.lines[head]))} |")

    def too_wide(self, match) -> list[dict[str, str]]:
        """The rows with more cells than their header: a bar in the middle of the words, which the reader takes for the end of a cell."""
        return [self._named(cells(self.lines[head]), cells(self.lines[n])) for head, lines in self._tables(match) for n in lines
                if len(cells(self.lines[n])) > len(cells(self.lines[head]))]

    def widen(self, match, column: str) -> None:
        """One more column, the last, in the tables that lack it; a row gets its cell when it is written."""
        for head, _ in self._tables(match):
            if column not in cells(self.lines[head]):
                self.lines[head] = f"{self._closed(self.lines[head])} {column} |"
                if head + 1 < len(self.lines) and self._rule(head + 1):
                    self.lines[head + 1] = f"{self._closed(self.lines[head + 1])}---|"

    @staticmethod
    def _closed(line: str) -> str:
        """The line of a row with its last bar, which whoever writes by hand may leave out."""
        line = line.rstrip()
        return line if re.search(r"(?<!\\)\|$", line) else f"{line} |"

    def drop(self, match, who) -> None:
        for n, row in reversed(self._rows(match)):
            if who(row):
                del self.lines[n], self.feeds[min(n, len(self.feeds) - 1)]

    def set(self, match, who, column: str, value: str) -> None:
        """One cell of the rows `who` is true of, the others as they were written; a row cut short gets the cells it lacks."""
        for head, lines in self._tables(match):
            at = cells(self.lines[head])
            for n in lines if column in at else []:
                if who(self._named(at, cells(self.lines[n]))):
                    self.lines[n] = self._with(self.lines[n], at.index(column), len(at), value)

    @staticmethod
    def _with(line: str, at: int, wide: int, value: str) -> str:
        parts = re.split(r"(?<!\\)\|", Page._closed(line))
        while len(parts) < wide + 2:
            parts.insert(-1, " ")
        parts[at + 1] = f" {value} " if value else " "
        return "|".join(parts)
