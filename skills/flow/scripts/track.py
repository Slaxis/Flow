"""The track, for flow.py (F105): the order the author left their features in, and the pointer of the release on it.
Up to the pointer is the stretch, what the release still lacks; after it, what waits for the next one."""
from __future__ import annotations

import re
from difflib import SequenceMatcher
from pathlib import Path

BUILT = ("built", "review", "dev", "done")  # what no longer waits to be built


def pointer(now: dict) -> str | None:
    """The pointer while it stands for something: on the track, and not of a release already closed."""
    t = now.get("track")
    if not t or t["pointer"] not in t["ids"] or t["pointer"] not in now["state"]:
        return None
    return None if t["pointer"] in now["closed_in"] else t["pointer"]  # done is not closed, with no integration branch


def stretch(now, to: str | None = None) -> list[str]:
    """What is left to build up to the pointer, in the order of the track, each after what it depends on."""
    to = to or pointer(now)
    if not to:
        return []
    ids = now["track"]["ids"]
    return in_order(now, ids[:ids.index(to) + 1])


def in_order(now, ids: list[str]) -> list[str]:
    """What is left to build of these ids, each after what it depends on; the hand test is no work."""
    out, seen = [], set()

    def visit(i: str) -> None:
        if i in seen or i not in now["state"] or now["state"][i] in BUILT:
            return
        seen.add(i)
        for d in re.findall(r"\b[A-Z]+\d+[a-z]?\b", now["deps"].get(i, "")):
            visit(d)
        out.append(i)

    for i in ids:
        visit(i)
    return now.planned(out)


def refusal(now, to: str) -> str | None:
    """Why the pointer cannot stand on this id, or None."""
    t = now.get("track")
    if not t:
        return "nenhuma trilha neste plano: `/roadmap` a grava primeiro"
    if to not in now["state"]:
        return f"{to} não está no Backlog"
    if to in now.project.hand:
        return f"{to} é o teste na mão: o ponteiro fica numa feature"
    if to in now["closed_in"]:
        return f"{to} já está feita, num release fechado"
    if to not in t["ids"]:
        return f"{to} não está na trilha: `/roadmap` a põe no lugar dela"
    return None


def move_pointer(path: Path, to: str) -> None:
    """Writes the pointer in the row of the track, and nothing else of the roadmap."""
    with path.open(encoding="utf-8", newline="") as f:
        lines = f.read().splitlines(keepends=True)
    head = next(k for k, line in enumerate(lines) if re.match(r"\s*\|\s*(Ponteiro|Pointer)\s*\|\s*(Trilha|Track)\s*\|", line))
    lines[head + 2] = re.sub(r"^(\s*\|)[^|]*\|", lambda m: f"{m[1]} {to} |", lines[head + 2])
    with path.open("w", encoding="utf-8", newline="") as f:
        f.write("".join(lines))


def track_header(now) -> list[str]:
    to = pointer(now)
    if not to:
        return []
    n = len(stretch(now))
    return [f"◆ **{to}** · " + (f"falta{'m' if n != 1 else ''} {n} até ele" if n else "alcançado: nada a construir até ele")]


def track_problems(now) -> list[str]:
    t = now.get("track")
    if not t:
        return []
    ids = t["ids"]
    out = [("repetida na trilha", sorted({i for i in ids if ids.count(i) > 1})),
           ("na trilha, sem item no Backlog", [i for i in dict.fromkeys(ids) if i not in now["state"]]),
           ("fora da trilha", [i for i in now["features"] if i not in ids and now["state"].get(i) not in BUILT])]
    lines = [f"{label}: {', '.join(found)}" for label, found in out if found]
    if t["pointer"] and t["pointer"] not in ids:
        lines.append(f"o ponteiro {t['pointer']} não está na trilha")
    return lines


def track_moves(now: dict, before: dict) -> list[str]:
    """What the author has to know of the order: what changed place, beyond what came in and what left."""
    new, old = now.get("track"), before.get("track")
    if not new or not old:
        return []
    a, b = ([i for i in dict.fromkeys(t["ids"]) if i in o["ids"]] for t, o in ((old, new), (new, old)))
    still = {i for m in SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks() for i in a[m.a:m.a + m.size]}
    moved = [i for i in b if i not in still]
    out = [f"mudaram de lugar na trilha: {', '.join(moved)}"] if moved else []
    if new["pointer"] != old["pointer"]:
        out.append(f"o ponteiro andou: {old['pointer'] or '—'}→{new['pointer'] or '—'}")
    return out


def track_table(now) -> list[str]:
    """The track as it stands: what is left to build, in order, with the pointer on it."""
    t = now.get("track")
    if not t:
        return ["nenhuma trilha neste plano ainda: `/roadmap` grava a ordem, e o ponteiro anda sobre ela"]
    to = pointer(now)
    ahead = stretch(now)
    rest = [i for i in in_order(now, t["ids"]) if i not in ahead]
    out = [f"### ◆ A trilha · {len(ahead)} até o ponteiro, {len(rest)} depois", "", "| # | Id | O quê | Estado | Depende de |",
           "|:-:|---|---|---|---|"]
    room = max(5, 10 - len(ahead))  # the first 10 of the plan, at least
    row = lambda n, i: (f"| {n} | {i} | {now['names'].get(i) or now['titles'].get(i, '')[:80]} | {now['state'][i]} | "
                        f"{now['deps'].get(i, '')} |")
    out += [row(n, i) for n, i in enumerate(ahead, 1)]
    out.append(f"| ◆ | **{to}** | o ponteiro: aqui o release é montado e testado | {now['state'][to]} | |" if to else
               "| ◆ | — | sem ponteiro: `/leap <id>` o põe na trilha | | |")
    out += [row(n, i) for n, i in enumerate(rest[:room], len(ahead) + 1)]
    if len(rest) > room:
        out.append(f"| | … | mais {len(rest) - room} depois | | |")
    return out
