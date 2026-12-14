"""The baseline C_0 of the canon (T8): canon_stats over each project of a workspace, and Flow itself.

    python research/baseline.py <workspace folder> <out.json>

Read-only on every project: nothing is written in them. The projects are named by their workspace name,
never by a path of the author's machine. Each line keeps the commit it measured, so it can be measured
again; the summary holds the measures of the canon that flow.py compares release to release (F11).
"""
import datetime as dt
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "skills" / "flow" / "scripts"))
sys.path.insert(0, str(HERE.parent / "skills" / "canon" / "scripts"))
import canon_stats  # noqa: E402
import flow  # noqa: E402


# how big the project is, beside the measures of the principles
SIZE = ["source_files", "source_tokens", "test_tokens"]


def measure(name: str, home: Path) -> dict:
    p = flow.Project(home, home / ".claude" / "flow.json")
    data = canon_stats.analyze(str(p.root), str(p.root / ".flow" / "layers.toml"), 10, True)
    return {
        "project": name, "title": p.title, "preset": p.cfg.get("preset"),
        "version": flow.plan(p)["version"],
        "head": flow.git(p.root, "rev-parse", "--short=7", "HEAD"),
        "languages": data["graph"]["languages_analyzed"],
        "summary": {k: data["summary"].get(k) for k in [k for k, *_ in flow.CANON_MEASURES] + SIZE},
    }


def main(ws_dir: str, out: str) -> int:
    ws = Path(ws_dir).resolve()
    projects = json.loads((ws / ".claude" / "flow-workspace.json").read_text(encoding="utf-8"))["projects"]
    rows = [measure("flow", HERE.parent)]
    rows += [measure(name, ws / folder) for name, folder in sorted(projects.items())]
    doc = {"at": dt.date.today().isoformat(), "flow": (HERE.parent / "skills" / "flow" / "VERSION").read_text().strip(),
           "what": "C_0: the canon of each project before the research measures releases", "projects": rows}
    Path(out).write_text(json.dumps(doc, ensure_ascii=False, indent=1, default=int) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:3]))
