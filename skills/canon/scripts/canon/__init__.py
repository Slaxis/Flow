"""The canon of a repo, measured (Flow). Standard library only; it does not run the repo's code.

`analyze` puts what the caller gives on a board and runs the machines over it: `board.py` is the board,
`machines/` are the machines, and the other files are what they use to read a repo (its files, its
languages, its graph, its layers, its history)."""
import os

from .board import run_machines
from .machines import code, history, reading, report, tests

GIVEN = ("root", "layers_path", "top", "use_git")  # what `analyze` puts on the board before any machine runs
# Every machine of the canon. Inside a level of the pipeline the order is the order of this list.
MACHINES = [fn.machine for fn in (
    reading.read_files, reading.sizes, reading.python_graph, reading.language_graphs, reading.whole_graph,
    reading.source_graph, code.module_measures, code.package_measures, code.layer_measures, tests.test_reach,
    tests.test_measures, code.dead_code, history.history, code.function_measures, code.duplicated_code,
    report.summarize, report.size_section, report.graph_section, report.report)]


def analyze(root, layers_path=None, top=10, use_git=True):
    """The measures of a repo as a canon: the machines, run over one board in the order `pipeline` gives."""
    given = dict(zip(GIVEN, (os.path.abspath(root), layers_path, top, use_git)))
    return run_machines(MACHINES, given)["report"]
