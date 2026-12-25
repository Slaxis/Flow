#!/usr/bin/env python3
"""Flow keeps itself up to date (F50): a hook of Claude Code runs this at the start of a session.

    update.py              what the hook runs: at most once a day, asks the remote for its newest release tag
    update.py --install    adds the hook to ~/.claude/settings.json (the installers call it)
    update.py --remove     takes the hook out (the uninstallers call it)
    update.py --off | --on stops and starts the daily check; an install does not turn it back on

It changes the clone by itself only when that is safe: on `main`, with no change of the user, and the new
release straight ahead of it. In any other case it says once, for each release, that there is one. A failure
(no network, no git) is silent: a session never waits long, nor stops, because of an update.

After an update it says what changed (F134): the rows of `docs/CHANGES.md` between the version that was here and
the new one. It keeps the two versions, and the first header of `flow.py` shows the same rows, once.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import date
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
CLAUDE = Path.home() / ".claude"
STATE = CLAUDE / "flow-update.json"
SETTINGS = CLAUDE / "settings.json"
HOOK = "skills/flow/scripts/update.py"
BRANCH = "main"
ONE_LINE = "https://github.com/Slaxis/Flow#install"
CHANGELOG = REPO / "docs" / "CHANGES.md"
SHOWN = 5  # the rows of the changelog a message carries; the rest is counted, with the path of the file
ROW = re.compile(r"^\|\s*(\d+\.\d+\.\d+)\s*\|[^|]*\|\s*(.*?)\s*\|\s*$")


def git(*args: str, wait: int = 30) -> str | None:
    """What git answers, or None when it fails or takes too long. It never asks for a password, in the terminal
    or in a window, and it reads this repo only: a GIT_DIR left in the environment would name another."""
    env = {k: v for k, v in os.environ.items() if k not in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE")}
    env.update(GIT_TERMINAL_PROMPT="0", GCM_INTERACTIVE="never", GIT_ASKPASS="", GIT_SSH_COMMAND="ssh -oBatchMode=yes")
    try:
        # To a file, not a pipe: git leaves a child holding the pipe, and the time limit would wait for it too.
        with tempfile.TemporaryFile() as out:
            run = subprocess.run(["git", "-C", str(REPO), *args], stdin=subprocess.DEVNULL, stdout=out,
                                 stderr=subprocess.DEVNULL, env=env, timeout=wait)
            out.seek(0)
            answer = out.read().decode("utf-8", errors="replace").strip()
    except (OSError, subprocess.TimeoutExpired):
        return None
    return answer if run.returncode == 0 else None


def number(text: str) -> tuple[int, ...] | None:
    m = re.fullmatch(r"v?(\d+)\.(\d+)\.(\d+)", text.strip())
    return tuple(int(x) for x in m.groups()) if m else None


def installed() -> str:
    return (REPO / "skills" / "flow" / "VERSION").read_text(encoding="utf-8").strip()


def read_state() -> dict:
    try:
        state = json.loads(STATE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return state if isinstance(state, dict) else {}


def write(path: Path, data: dict) -> None:
    """Whole or not at all: a settings file cut halfway would lose what the user keeps there."""
    path = path.resolve()
    path.parent.mkdir(parents=True, exist_ok=True)
    new = path.with_name(path.name + ".flow-new")
    new.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    try:
        if path.exists():
            shutil.copymode(path, new)
        os.replace(new, path)
    except OSError:  # a file that refuses to be replaced: nothing of the try is left beside it
        try:
            os.chmod(new, 0o600)
            new.unlink()
        except OSError:
            pass
        raise


# ----------------------------------------------------------------------------------------- what changed

def changes(before: str, after: str) -> list[tuple[str, str]]:
    """The rows of the changelog above `before` and up to `after`, the newest first: the version, what you see."""
    low, high = number(before), number(after)
    try:
        lines = CHANGELOG.read_text(encoding="utf-8").splitlines()
    except (OSError, ValueError):
        return []
    rows = [m.groups() for m in map(ROW.match, lines) if m]
    return sorted(((v, text) for v, text in rows if low and high and low < number(v) <= high),
                  key=lambda row: number(row[0]), reverse=True) if low and high else []


def told(first: str, before: str, after: str) -> str:
    """The message of an update: its first line, then the rows of the changelog between the two versions."""
    rows = changes(before, after)
    lines = [first, *(f"- {v}: {text}" for v, text in rows[:SHOWN])]
    if len(rows) > SHOWN:
        lines.append(f"- and {len(rows) - SHOWN} more: {CHANGELOG}")
    return "\n".join(lines)


def keep_move(state: dict, before: str, after: str) -> str:
    """Keeps the two versions for the first header of `flow.py` to show. A move not shown yet keeps its start, which
    this returns: two updates in a row are told as one."""
    waiting = state.get("changed")
    start = waiting.get("from") if isinstance(waiting, dict) and number(str(waiting.get("from"))) else before
    state.update(changed={"from": start, "to": after}, seen=after)
    return start


def is_installed(script: str) -> bool:
    """This script was run through its link in `~/.claude/skills`, as the skills run it. A checkout run by its own
    path is of who builds or tests Flow."""
    here = os.path.normcase(os.path.normpath(os.path.abspath(script)))
    return here.startswith(os.path.normcase(str(CLAUDE / "skills")) + os.sep)


def waiting(script: str) -> tuple[str, str] | None:
    """The move the header has not shown yet: the version that was here when it began, and the one of now, which may be
    past the one the update reached (a pull by hand after it). Only the Flow that is installed shows it, and clears
    it: a run by another path reads nothing of the home."""
    if not is_installed(script):
        return None
    move = read_state().get("changed")
    before, have = str(move.get("from")) if isinstance(move, dict) else "", installed()
    return (before, have) if number(before) and number(have) and number(before) < number(have) else None


def shown() -> None:
    """The header showed it: it is not said again."""
    state = read_state()
    if state.pop("changed", None) is not None:
        write(STATE, state)


def noticed(state: dict) -> str | None:
    """The update made by the code of before F134, which kept no record of it: the version that was here, read from
    what git keeps of the last merge. Asked once on a machine (`seen` marks it), and only of a clone on `main`: a
    checkout of another branch moves at every merge of who builds Flow, and is no release."""
    if "seen" in state:
        return None
    have = state["seen"] = installed()
    if not (REPO / ".git").exists() or git("symbolic-ref", "--short", "HEAD") != BRANCH:
        return None
    before = git("show", "ORIG_HEAD:skills/flow/VERSION") or ""
    return before if number(before) and number(have) and number(before) < number(have) else None


# ---------------------------------------------------------------------------------------------- the check

def newer(listing: str | None, have: str) -> list[str]:
    """The version tags of a listing above the installed one, the newest first."""
    tags = [line.rpartition("refs/tags/")[2] for line in (listing or "").splitlines()]
    return sorted((t for t in tags if (number(t) or (0,)) > (number(have) or (0,))), key=number, reverse=True)


def newest_release(have: str) -> str | None:
    """The newest tag of `main` above the installed version. A tag somewhere else is no release, and hides none."""
    if not newer(git("ls-remote", "--tags", "--refs", "origin", "v*", wait=8), have):
        return None
    if git("fetch", "-q", "origin", f"+refs/heads/{BRANCH}:refs/remotes/origin/{BRANCH}",
           "+refs/tags/v*:refs/tags/v*") is None:
        return None
    merged = newer(git("tag", "--list", "v*", "--merged", f"refs/remotes/origin/{BRANCH}"), have)
    return merged[0] if merged else None


def why_not(tag: str) -> str | None:
    """Why this clone cannot follow the release by itself; None when it can."""
    if git("symbolic-ref", "--short", "HEAD") != BRANCH:
        return f"it is not on `{BRANCH}`"
    if git("status", "--porcelain", "--untracked-files=no") != "":
        return "it has changes not committed"
    if git("merge-base", "--is-ancestor", "HEAD", tag) is None:
        return "it has commits the release does not"
    return None


def relink() -> bool:
    """A release may bring a skill this machine has no link to: the installer makes it. False when it could not."""
    linked = lambda: all((CLAUDE / "skills" / s.name).exists() for s in (REPO / "skills").iterdir() if s.is_dir())
    if linked():
        return True
    command = (["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(REPO / "install.ps1")]
               if sys.platform == "win32" else ["sh", str(REPO / "install.sh")])
    try:
        subprocess.run(command, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=30)
    except (OSError, subprocess.TimeoutExpired):
        return False
    return linked()


def follow(state: dict, have: str) -> dict | None:
    """Asks the remote for a release and follows it when that is safe. What to say, or None. The remote may take
    seconds, and a header of another session may clear what changed meanwhile: what is written after the wait starts
    from the file as it is then, never from the `state` read before it."""

    def once(key: str, text: str) -> dict | None:
        if state.get("told") == key:
            return None
        write(STATE, {**read_state(), "told": key})
        return {"systemMessage": text}

    if not (REPO / ".git").exists():
        return once("zip", f"Flow {have} came from a zip and cannot update itself. "
                           f"To follow new releases, install it from GitHub: {ONE_LINE}")
    tag = newest_release(have)
    if not tag:
        return None
    why = why_not(tag)
    if not why and git("merge", "-q", "--ff-only", tag) is None:
        why = "git refused the merge"
    if why:
        return once(tag, f"Flow {tag[1:]} is out (here: {have}). {REPO} did not update itself: {why}. "
                         "Open Claude Code there and say \"update flow\".")
    state = read_state()
    start = keep_move(state, have, tag[1:])
    write(STATE, state)
    missing = "" if relink() else " A new skill has no link yet: run the installer of that folder."
    return {"systemMessage": told(f"Flow updated itself: {start} → {tag[1:]}.{missing}", start, tag[1:]),
            "hookSpecificOutput": {"hookEventName": "SessionStart", "reloadSkills": True}}


def check(today: str) -> dict | None:
    """What the hook answers to Claude Code, or None for nothing to say."""
    state = read_state()
    if state.get("off"):
        return None
    was, have = dict(state), installed()
    before = noticed(state)
    news = None
    if before:
        start = keep_move(state, before, have)
        news = {"systemMessage": told(f"Flow is now {have} (it was {start}).", start, have)}
    if state.get("checked") == today:
        if state != was:
            write(STATE, state)
        return news
    state["checked"] = today
    write(STATE, state)
    answer = follow(state, have)
    if news and answer and "hookSpecificOutput" not in answer:
        answer = {"systemMessage": news["systemMessage"] + "\n\n" + answer["systemMessage"]}
    return answer or news


# ----------------------------------------------------------------------------------------------- the hook

def is_ours(hook) -> bool:
    words = [hook.get("command"), *(hook.get("args") or [])] if isinstance(hook, dict) else []
    return any(isinstance(w, str) and w.replace("\\", "/").endswith(HOOK) for w in words)


def set_hook(on: bool) -> str:
    """The hook in the user's settings, added or taken out; everything else there stays as it was."""
    try:
        text = SETTINGS.read_text(encoding="utf-8-sig") if SETTINGS.exists() else ""
        settings = json.loads(text) if text.strip() else {}
        groups = settings.get("hooks", {}).get("SessionStart", [])
        kept = [{**g, "hooks": [h for h in g["hooks"] if not is_ours(h)]} for g in groups]
    except (OSError, ValueError, AttributeError, TypeError, KeyError) as e:
        return f"updates  off: {SETTINGS} could not be read ({type(e).__name__}), so it was not touched"
    kept = [new for new, old in zip(kept, groups) if new["hooks"] or not old["hooks"]]
    if on:
        python = getattr(sys, "_base_executable", None) or sys.executable  # not the one of a venv, which goes away
        kept.append({"matcher": "startup", "hooks": [
            {"type": "command", "command": python, "args": [(CLAUDE / HOOK).as_posix()], "timeout": 90}]})
    if kept != groups:
        hooks = {**settings.get("hooks", {}), "SessionStart": kept}
        if not kept:
            del hooks["SessionStart"]
        settings["hooks"] = hooks
        if not hooks:
            del settings["hooks"]
        write(SETTINGS, settings)
    return "updates  once a day, by itself (update.py --off stops it)" if on else "updates  off"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="update.py", description=__doc__.splitlines()[0])
    for name in ("install", "remove", "on", "off"):
        ap.add_argument(f"--{name}", action="store_true")
    a = ap.parse_args(argv)
    if a.on or a.off:
        write(STATE, {**read_state(), "off": a.off})
    if a.install and read_state().get("off"):
        print("updates  off, as you left it (update.py --on starts it)")
    elif a.install or a.on:
        print(set_hook(True))
    elif a.remove or a.off:
        print(set_hook(False))
    else:
        try:
            answer = check(date.today().isoformat())
        except (OSError, ValueError, subprocess.SubprocessError):
            answer = None
        if answer:
            print(json.dumps(answer))
    return 0


if __name__ == "__main__":
    sys.exit(main())
