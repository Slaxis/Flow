"""The machines of the canon, one file per thing measured. Each machine says which blocks of the canon it
measures; one that says nothing measures the three."""
from ..board import machine as _machine

BLOCKS = ("requirement", "code", "tests")  # the three parts of a canon


def machine(*writes, block=BLOCKS):
    """A step of `analyze` (T35): the function under it becomes a `Machine`. It reads the entries of the board
    named by its parameters and returns the entries declared here, no more and no fewer. `block`: the parts of
    the canon it measures."""
    return _machine(*writes, block=block)
