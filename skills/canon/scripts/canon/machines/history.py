"""The machine of the history: what changes most, and what changes together."""

from . import machine
from ..git import git_history


def hotspots(changes, churn, fn_all, info, sources):
    """The code files by how much they change times how large they are, the hottest first."""
    maxc = {}
    for f in fn_all:
        maxc[f["file"]] = max(maxc.get(f["file"], 0), f["complexity"])
    spots = [{"file": f, "changes": changes[f], "churn_lines": churn[f], "tokens": info[f]["tokens"],
              "max_complexity": maxc.get(f), "score": changes[f] * info[f]["tokens"]} for f in sources if changes[f]]
    return sorted(spots, key=lambda h: (-h["score"], h["file"]))


@machine("hist")
def history(root, use_git, top, files, info, fn_all, src_set, program_of):
    """What git says: the commits, the files that change together and the code that changes most (C6). The folders of one
    program are one package (T103)."""
    code_files = {r for r, d in info.items() if d["kind"] == "source"}
    hist = git_history(root, files, top, code_files, program_of) if use_git else {"available": False, "reason": "--no-git"}
    changes, churn = hist.pop("changes", None), hist.pop("churn", None)
    if hist.get("available") and hist.get("commits"):
        hist["files_changed_ever"] = sum(1 for f in files if changes[f])
        hist["hotspots"] = hotspots(changes, churn, fn_all, info, src_set | code_files)[:top]
    return {"hist": hist}
