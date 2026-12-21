# 0005 · The ledger stays out of git

- **Status:** accepted
- **Date:** 2026-12-12

## Context

`flow.py --ledger` writes one line after a batch closes, counting from the commit where it started to the
last one. The line cannot be in the commits it counts, so the file was always left out of any commit: every
repo showed `?? .claude/flow-ledger.jsonl`, and every session found it pending. In two projects whose
`.claude/` sits outside the game's repo, `root` pointed at that folder, so git was the repo of the workspace
above, and `--ledger` refused every base.

## Decision

1. **The ledger is never committed.** `flow.py --ledger` adds its path to the `.gitignore` of the repo that
   holds it, the first time, unless it is already ignored. `/flow init` writes it that way from the start.
   [P] 2026-12-20 (F93): it adds only its two lines, in the file's own line ending, and leaves the rest the same
   bytes, whatever their encoding; a `.gitignore` it cannot write stops nothing and is said once on stderr.
   [P] (F98): "already ignored" reads the rules even for a ledger an older Flow committed, so the lines go in once,
   escaped as a pattern; a tracked ledger stays tracked, and the line that writes them says how to take it out.
2. **`root` must land in the project's own repo.** When the git of `root` is a repo above the project,
   `flow.py` says so in the header, in `--sync` and in the refusal of `--ledger`.

## Consequences

- The ledger lives where the project lives (a synced folder keeps it); it has no git history.
- A project whose `.claude/` is outside its repo sets `root` to the repo's folder.
