"""Measures a repository as a canon (Flow). Standard library only; it does not run the repo's code.

Usage:
  python canon_stats.py [ROOT] [--layers FILE] [--out FILE.json] [--history FILE.jsonl] [--top N] [--no-git] [--since REV]
  python canon_stats.py --pipeline      the machines that measure, in the order they run

`--since REV` keeps in `objects` only what was made after that commit: a file with two classes, or a folder that mixes
subjects, that was already so is not named.

Output: JSON with size, dependency graph, layers, tests, duplication, dead code
candidates and git history. Tokens are estimated (characters / 4).

What depends on the language comes from data: one file per language in `../languages/*.json`, and the
project can bring its own in `ROOT/.claude/canon/languages/` (they win over Flow's by the `name`).
Python is the exception: it uses the `ast`, which is exact.

This file is the command line, and the list of the machines it runs. The measures are the package `canon`,
beside it: a board, the machines that write on it, and what they use to read a repo (T87).
"""
import argparse
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:  # `python -P` and PYTHONSAFEPATH leave the folder of the script out of the path
    sys.path.insert(0, HERE)

from canon.board import run_machines, show_pipeline  # noqa: E402
from canon.machines import code, history, objects, reading, report, tests, unread  # noqa: E402

GIVEN = ("root", "layers_path", "top", "use_git", "since")  # what `analyze` puts on the board before any machine runs
# Every machine of the canon. Inside a level of the pipeline the order is the order of this list.
MACHINES = [
    reading.read_files, reading.sizes, reading.python_graph, reading.language_graphs, reading.whole_graph,
    reading.source_graph, code.module_measures, code.package_measures, code.layer_measures, code.programs, tests.test_reach,
    tests.owing_a_test, tests.test_measures, code.dead_code, history.history, code.function_measures, code.duplicated_code,
    objects.objects, unread.other_reading, unread.unread,
    report.summarize, report.size_section, report.graph_section, report.report]


def analyze(root, layers_path=None, top=10, use_git=True, since=None):
    """The measures of a repo as a canon: the machines, run over one board in the order `pipeline` gives."""
    given = dict(zip(GIVEN, (os.path.abspath(root), layers_path, top, use_git, since)))
    return run_machines(MACHINES, given)["report"]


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
    text = ""
    if os.path.isfile(exclude):
        with open(exclude, encoding="utf-8") as f:
            text = f.read()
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
    p.add_argument("--since", metavar="REV", help="names only the files and folders that left the principles after REV")
    p.add_argument("--pipeline", action="store_true", help="prints the machines in the order they run, and stops")
    a = p.parse_args(argv)
    if a.pipeline:
        print(show_pipeline(MACHINES, GIVEN))
        return 0
    layers = a.layers or os.path.join(a.root, ".flow", "layers.toml")
    data = analyze(a.root, layers, a.top, not a.no_git, a.since)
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
