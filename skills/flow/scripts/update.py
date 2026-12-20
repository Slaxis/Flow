#!/usr/bin/env python3
"""Flow keeps itself up to date (F50): a hook of Claude Code runs this at the start of a session.

    update.py              what the hook runs: at most once a day, asks the remote for its newest release tag
    update.py --install    adds the hook to ~/.claude/settings.json (the installers call it)
    update.py --remove     takes the hook out (the uninstallers call it)
    update.py --off | --on stops and starts the daily check; an install does not turn it back on

It changes the clone by itself only when that is safe: on `main`, with no change of the user, and the new
release straight ahead of it. In any other case it says once, for each release, that there is one. A failure
(no network, no git) is silent: a session never waits long, nor stops, because of an update.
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
    if path.exists():
        shutil.copymode(path, new)
    os.replace(new, path)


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


def check(today: str) -> dict | None:
    """What the hook answers to Claude Code, or None for nothing to say."""
    state = read_state()
    if state.get("off") or state.get("checked") == today:
        return None
    state["checked"] = today
    write(STATE, state)

    def once(key: str, text: str) -> dict | None:
        if state.get("told") == key:
            return None
        write(STATE, {**state, "told": key})
        return {"systemMessage": text}

    if not (REPO / ".git").exists():
        return once("zip", f"Flow {installed()} came from a zip and cannot update itself. "
                           f"To follow new releases, install it from GitHub: {ONE_LINE}")
    have = installed()
    tag = newest_release(have)
    if not tag:
        return None
    why = why_not(tag)
    if not why and git("merge", "-q", "--ff-only", tag) is None:
        why = "git refused the merge"
    if why:
        return once(tag, f"Flow {tag[1:]} is out (here: {have}). {REPO} did not update itself: {why}. "
                         "Open Claude Code there and say \"update flow\".")
    missing = "" if relink() else " A new skill has no link yet: run the installer of that folder."
    return {"systemMessage": f"Flow updated itself: {have} → {tag[1:]}. What changed: "
                             f"{REPO / 'docs' / 'CHANGES.md'}.{missing}",
            "hookSpecificOutput": {"hookEventName": "SessionStart", "reloadSkills": True}}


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
