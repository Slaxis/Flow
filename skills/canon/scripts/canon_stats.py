"""Measures a repository as a canon (Flow). Standard library only; it does not run the repo's code.

Usage:
  python canon_stats.py [ROOT] [--layers FILE] [--out FILE.json] [--history FILE.jsonl] [--top N] [--no-git]
  python canon_stats.py --pipeline      the machines that measure, in the order they run

Output: JSON with size, dependency graph, layers, tests, duplication, dead code
candidates and git history. Tokens are estimated (characters / 4).

What depends on the language comes from data: one file per language in `../languages/*.json`, and the
project can bring its own in `ROOT/.claude/canon/languages/` (they win over Flow's by the `name`).
Python is the exception: it uses the `ast`, which is exact.
"""
import argparse
import json
import os
import subprocess
import sys

from canon import GIVEN, MACHINES, analyze
from canon.board import pipeline, run_machines, show_pipeline
# What this file held before it became the package `canon` (T87), for who still reads it from here.
from canon.files import *  # noqa: F401,F403
from canon.git import *  # noqa: F401,F403
from canon.graph import *  # noqa: F401,F403
from canon.languages import *  # noqa: F401,F403
from canon.layers import *  # noqa: F401,F403
from canon.machines import BLOCKS, machine  # noqa: F401
from canon.machines.code import *  # noqa: F401,F403
from canon.machines.history import *  # noqa: F401,F403
from canon.machines.reading import *  # noqa: F401,F403
from canon.machines.report import *  # noqa: F401,F403
from canon.machines.tests import *  # noqa: F401,F403
from canon.python import *  # noqa: F401,F403
from canon.stats import *  # noqa: F401,F403


def history_line(data):
    s = data["summary"]
    return {"at": data["generated_at"], "schema": data["schema"], **s}


def keep_out_of_git(path):
    """What /canon writes under .flow/ (its reports, its history) is regenerated with one command: it stays
    out of git, through the clone's .git/info/exclude, so no tracked file changes. What the author writes
    there (layers.toml) stays in git. Returns the line excluded, if one was."""
    d, name = os.path.split(os.path.abspath(path))
    # git itself says where d is in the repo: its top has the links resolved and d may not (/tmp on a Mac)
    prefix = subprocess.run(["git", "-C", d, "rev-parse", "--show-prefix"], capture_output=True, encoding="utf-8")
    if prefix.returncode != 0:
        return None
    rel = (prefix.stdout.strip() + name).split("/")
    if len(rel) < 2 or rel[0] != ".flow":
        return None
    line = "/.flow/" + rel[1] + ("/" if len(rel) > 2 else "")
    if subprocess.run(["git", "-C", d, "check-ignore", "-q", name]).returncode == 0:
        return None
    gp = subprocess.run(["git", "-C", d, "rev-parse", "--git-path", "info/exclude"], capture_output=True, encoding="utf-8")
    exclude = os.path.join(d, gp.stdout.strip())
    os.makedirs(os.path.dirname(exclude), exist_ok=True)
    text = open(exclude, encoding="utf-8").read() if os.path.isfile(exclude) else ""
    with open(exclude, "a", encoding="utf-8") as f:
        f.write(("" if not text or text.endswith("\n") else "\n")
                + "# Flow's /canon: reports and history, written locally, never committed\n" + line + "\n")
    return line


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("root", nargs="?", default=".")
    p.add_argument("--layers", help="layers file (default: ROOT/.flow/layers.toml)")
    p.add_argument("--out", help="writes the JSON to this file (default: stdout)")
    p.add_argument("--history", help="appends one summary line to this .jsonl")
    p.add_argument("--top", type=int, default=10)
    p.add_argument("--no-git", action="store_true")
    p.add_argument("--pipeline", action="store_true", help="prints the machines in the order they run, and stops")
    a = p.parse_args(argv)
    if a.pipeline:
        print(show_pipeline(MACHINES, GIVEN))
        return 0
    layers = a.layers or os.path.join(a.root, ".flow", "layers.toml")
    data = analyze(a.root, layers, a.top, not a.no_git)
    text = json.dumps(data, ensure_ascii=False, indent=1, default=int)
    if a.out:
        os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
        with open(a.out, "w", encoding="utf-8") as f:
            f.write(text)
        keep_out_of_git(a.out)
    else:
        sys.stdout.reconfigure(encoding="utf-8")
        print(text)
    if a.history:
        os.makedirs(os.path.dirname(os.path.abspath(a.history)), exist_ok=True)
        with open(a.history, "a", encoding="utf-8") as f:
            f.write(json.dumps(history_line(data), ensure_ascii=False, default=int) + "\n")
        keep_out_of_git(a.history)
    return 0


if __name__ == "__main__":
    sys.exit(main())
