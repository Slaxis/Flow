"""A board and the machines that write on it. A machine is a function: it reads the entries of the board
named by its parameters and returns the entries it declared. The pipeline orders the machines by those names
alone, so a new one enters by saying what it reads and what it writes. Nothing here knows what is measured."""


def machine(*writes, block=()):
    """Declares a function as a machine: what it writes, and the tags (`block`) of what it works on. What it
    reads are the names of its parameters."""
    def register(fn):
        reads = fn.__code__.co_varnames[:fn.__code__.co_argcount]
        fn.machine = {"name": fn.__name__, "run": fn, "reads": reads, "writes": writes, "block": tuple(block)}
        return fn
    return register


def pipeline(machines, given):
    """The machines in levels, by what each one declares: a machine comes after the ones that write what it
    reads, and those of one level do not depend on each other. Inside a level the order is that of the list, so
    the same machines always give the same order. Two machines writing one entry, or a read nobody writes, stop
    it before anything runs."""
    writer = {}
    for m in machines:
        for w in m["writes"]:
            if w in writer or w in given:
                raise ValueError(f"the board: '{w}' is written by {writer.get(w, 'the caller')} and by {m['name']}")
            writer[w] = m["name"]
    have, left, found = set(given), list(machines), []
    while left:
        ready = [m for m in left if have.issuperset(m["reads"])]
        if not ready:
            orphan = sorted({r for m in left for r in m["reads"]} - have - set(writer))
            raise ValueError("the board: " + (f"nobody writes {', '.join(orphan)}" if orphan else
                                              f"{', '.join(m['name'] for m in left)} wait for each other"))
        found.append(ready)
        have.update(w for m in ready for w in m["writes"])
        left = [m for m in left if m not in ready]
    return found


def run_machines(machines, board):
    """Runs the machines over the board, level by level, and holds each one to what it declared."""
    for level in pipeline(machines, board):
        for m in level:
            out = m["run"](*(board[r] for r in m["reads"]))
            if set(out) != set(m["writes"]):
                raise ValueError(f"the board: {m['name']} declared {sorted(m['writes'])} and wrote {sorted(out)}")
            board.update(out)
    return board


def show_pipeline(machines, given):
    """The pipeline as text, one machine per line: its level, its blocks, what it reads and what it writes."""
    out = []
    for n, level in enumerate(pipeline(machines, given)):
        for m in level:
            out.append(f"{n}  {m['name']}  [{', '.join(m['block'])}]  {', '.join(m['reads'])} -> {', '.join(m['writes'])}")
    return "\n".join(out)
