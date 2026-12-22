"""The energy of a batch, for scoreboard.py (F3): the tokens the agent really spent, read from the sessions that
Claude Code keeps on this machine. It reads only the counters, the model and the time of each answer, never what
was said, and it knows nothing of the plan. The format of those files is not promised by anyone: what it cannot
read it leaves out, and a batch it cannot measure has no cost."""
from __future__ import annotations

import datetime as dt
import json
import os
import re
from pathlib import Path

KINDS = {"in": "input_tokens", "read": "cache_read_input_tokens", "out": "output_tokens"}
DATA = json.loads((Path(__file__).resolve().parent.parent / "energy.json").read_text(encoding="utf-8"))
IDLE = 300  # seconds: a longer silence between two answers is the author's time, not the agent's


def moment(text) -> dt.datetime | None:
    try:
        t = dt.datetime.fromisoformat(str(text).replace("Z", "+00:00"))
    except ValueError:
        return None
    return t if t.tzinfo else None


def _name(folder) -> str:
    """The folder Claude Code keeps the sessions of a folder in: two different ones may share it (`a/b`, `a-b`)."""
    return re.sub(r"[^A-Za-z0-9]", "-", str(folder))


def _opened_in(session: Path) -> str | None:
    """The folder a session was opened in: the first `cwd` it names."""
    try:
        with session.open(encoding="utf-8", errors="replace") as f:
            for line in f:
                if '"cwd"' in line:
                    try:
                        return str(json.loads(line)["cwd"])
                    except (ValueError, KeyError, TypeError):
                        continue
    except OSError:
        pass
    return None


def session_files(folders: list[Path], since: dt.datetime | None) -> list[tuple[Path, bool]]:
    """The sessions opened in these folders and touched since then, and whether each is of an agent of one."""
    root = Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude") / "projects"
    own = {os.path.normcase(str(f)) for f in folders}
    out, others = {}, {}
    for name in {_name(f) for f in folders}:
        for path in (root / name).glob("**/*.jsonl"):
            if since is not None and path.stat().st_mtime < since.timestamp():
                continue
            parts = path.relative_to(root / name).parts
            session = root / name / (parts[0] if len(parts) == 1 else parts[0] + ".jsonl")
            if session not in others:
                cwd = _opened_in(session)
                others[session] = cwd is not None and _name(cwd) == name and os.path.normcase(cwd) not in own
            if not others[session]:
                out[path] = "subagents" in parts
    return sorted(out.items(), key=lambda f: (f[1], f[0]))  # a fork repeats its session: the answer is of the session


def _answer(line: str) -> tuple[str, dt.datetime, str, dict[str, int]] | None:
    try:
        d = json.loads(line)
        m = d["message"]
        u, at = m["usage"], moment(d["timestamp"])
        if d["type"] != "assistant" or at is None:
            return None
        n = {k: int(u.get(field) or 0) for k, field in KINDS.items()}
        n["w1h"] = int((u.get("cache_creation") or {}).get("ephemeral_1h_input_tokens") or 0)
        n["w5"] = int(u.get("cache_creation_input_tokens") or 0) - n["w1h"]
        return (str(m["id"]), at, str(m.get("model")), n) if any(n.values()) else None  # none read: not a cost of 0
    except (ValueError, KeyError, TypeError, AttributeError):
        return None


def answers(folders: list[Path], since: dt.datetime | None) -> list[dict]:
    """Each answer once: a session repeats it, line by line, as it grows."""
    seen = {}
    for path, agent in session_files(folders, since):
        try:
            with path.open(encoding="utf-8", errors="replace") as f:
                found = [a for a in (_answer(line) for line in f if '"usage"' in line) if a]
        except OSError:
            continue
        for i, at, model, n in found:
            old = seen.get(i)
            if old:
                old["n"] = {k: max(v, n[k]) for k, v in old["n"].items()}
            else:
                seen[i] = {"at": at, "model": model, "n": n, "agent": path.stem if agent else None}
    return sorted(seen.values(), key=lambda a: a["at"])


def _own_weights(model: str) -> dict | None:
    """What a model weighs of its own, by its name with no date nor provider around it; None when nobody read its prices."""
    m = re.search(r"claude-[a-z]+-\d+(?:-\d{1,2})?(?!\d)", model)
    return DATA["models"].get(m[0]) if m else None


def energy(by_model: dict[str, dict[str, int]]) -> float:
    return sum({**DATA["weights"], **(_own_weights(model) or {})}[k] * v for model, n in by_model.items() for k, v in n.items())


def unweighed(*costs: dict | None) -> list[str]:
    """The models of these costs that weigh by the common weights only because their own were never read (F146)."""
    return sorted({m for c in costs if c for who in ("main", "agents") for m in c.get(who) or {} if _own_weights(m) is None})


def weighed(cost: dict) -> dict:
    """A cost of the ledger by the weights of today: the line keeps the tokens, so a weight that was wrong is put right in
    every batch before it (F146). The talk keeps only its sum, and stays."""
    if not cost.get("main") and not cost.get("agents"):
        return cost
    try:
        main, agents = energy(cost.get("main") or {}), energy(cost.get("agents") or {})
    except (AttributeError, KeyError, TypeError):  # tokens it cannot read: the number of the day stands
        return cost
    return {**cost, "energy": round(main + agents), "agents_energy": round(agents)}


def _sum(found: list[dict]) -> dict[str, dict[str, int]]:
    out: dict[str, dict[str, int]] = {}
    for a in found:
        n = out.setdefault(a["model"], dict.fromkeys(("in", "w5", "w1h", "read", "out"), 0))
        for k in n:
            n[k] += a["n"][k]
    return {m: n for m, n in out.items() if any(n.values())}


def cost(folders: list[Path], start: dt.datetime, end: dt.datetime, last: dt.datetime | None) -> dict | None:
    """What was spent from start to end: the counters, by model, of the session and of its agents, and their
    energy. `last` is the line before in the ledger: what was spent from it to start is the talk that led to the
    batch, and nothing before it counts again."""
    begin = max(start, last) if last else start
    found = answers(folders, min(begin, last) if last else begin)
    batch = [a for a in found if begin < a["at"] <= end]
    talk = [a for a in found if last and last < a["at"] <= begin]
    if not batch:
        return None
    main, agents = _sum([a for a in batch if not a["agent"]]), _sum([a for a in batch if a["agent"]])
    gaps = [(b["at"] - a["at"]).total_seconds() for a, b in zip(batch, batch[1:])]
    return {"energy": round(energy(main) + energy(agents)), "agents_energy": round(energy(agents)),
            "talk": round(energy(_sum(talk))), "active_minutes": round(sum(g for g in gaps if g <= IDLE) / 60),
            "opened": len({a["agent"] for a in batch if a["agent"]}), "main": main, "agents": agents}


def skills_tokens() -> int:
    """The size of Flow's own instructions, in tokens (characters ÷ 4): the cheap sign of the machine that built."""
    skills = Path(__file__).resolve().parents[2]
    return sum(len(f.read_text(encoding="utf-8")) for f in skills.rglob("*.md")) // 4


# ---------------------------------------------------------------- the energy by mode and effort

def short(n: float) -> str:
    return f"{n / 1e6:.1f}M" if n >= 999_500 else f"{round(n / 1000)}k"


def measured(lines: list[dict]) -> list[dict]:
    return [l for l in lines if l.get("kind") == "feature" and l.get("ids") and l.get("cost")]


def per_feature(lines: list[dict], mode: str | None = None, effort: str | None = None) -> tuple[float, int] | None:
    """The mean energy of a feature and how many it comes from, in one mode and effort when they are given."""
    found = [l for l in measured(lines) if mode in (None, l.get("mode")) and effort in (None, l.get("effort"))]
    n = len({i for l in found for i in l["ids"]})  # built and then merged are two lines of one feature
    return (sum(l["cost"]["energy"] for l in found) / n, n) if n else None


def energy_line(line: dict) -> str:
    """The energy of a release that closes; a batch prints its own in the block of the turn (F142)."""
    c = line.get("cost")
    if not c:
        return "⚡ não medida: não achei as sessões do agente"
    names = unweighed(c)
    return f"⚡ {short(c['energy'])} · {c['active_minutes']} min" + (f" · ⚠️ sem peso: {', '.join(names)}" if names else "")


def energy_table(title: str, lines: list[dict], modes: tuple, efforts: tuple) -> list[str]:
    out = [f"### ⚡ A energia de {title}", ""]
    if not measured(lines):
        return out + ["nada medido ainda: o próximo lote que fechar grava o custo dele"]
    out += ["| modo × effort | " + " | ".join(efforts) + " |", "|---|" + ":-:|" * len(efforts)]
    for m in modes:
        cells = [per_feature(lines, m, e) for e in efforts]
        out.append(f"| `{m}` | " + " | ".join(f"{short(c[0])} · {c[1]}" if c else "—" for c in cells) + " |")
    out += ["", "Cada casa: a energia média de uma feature · quantas features. A unidade é um token de entrada; os "
                "outros pesam pelo preço deles (saída 5×, reler o cache até 0,1×)."]
    if names := unweighed(*(l["cost"] for l in measured(lines))):
        out.append(f"⚠️ sem peso próprio, na conta pelo peso comum: {', '.join(names)}.")
    unmeasured = sum(1 for l in lines if l.get("kind") == "feature" and not l.get("cost"))
    if unmeasured:
        out.append(f"{unmeasured} lote{'s' if unmeasured != 1 else ''} sem custo medido fica{'m' if unmeasured != 1 else ''} de fora.")
    return out
