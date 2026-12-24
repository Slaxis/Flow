"""The canon of a repo, measured (Flow). Standard library only; it does not run the repo's code.

The parts, in the direction they depend: `board.py` is a board and the machines that write on it; `files.py`,
`stats.py`, `graph.py`, `python.py`, `layers.py`, `languages.py` and `git.py` read one thing of a repo each;
`machines/` are the machines of the canon, one file per thing measured. Which machines run, and in which
order, is said by who uses them: `../canon_stats.py`. This file imports nothing, so no folder here depends on
the one that depends on it."""
