# 0002 · One Flow: presets per project, and workspaces

- **Status:** accepted
- **Date:** 2026-12-03

## Context

The author works in four places with the same skills: alone on his own games (`Arcade/own`), with
another developer and an artist (`Arcade/duo`), alone for clients (`freelance`), and inside a company's
process, with a product owner and a tracker. Two questions followed: one Flow or two ("indie" and
"corporate"), and how three sessions (one on the engine, one in each game) work on code that depends on
each other without stepping on each other.

## Decision

1. **One Flow. The way of working belongs to the project, not to the user.** What differs between the
   four places is five fields of `flow.json`: `ship`, `provider`, `review`, `tracker`, `origin`. A
   **preset** (`indie`, `client`, `team`, `corporate`) only fills them at `/flow init`; the folder a
   session opens in decides, so there is no mode to switch and none to forget.
2. **What is a company's or a client's stays in that project's `flow.md`.** A tracker adapter for
   `corporate` comes later.
3. **A workspace** is a folder above several projects, with `.claude/flow-workspace.json`: a name and a
   folder per project, and the project that folder's session works on (`home`).
4. **A session writes only in its own project.** A library checked out inside a project (`uses`) is
   read-only there.
5. **Coordination is by requests, not by a shared file.** A project asks with a row of its own roadmap
   (`R1`, to whom, the author's words, what waits); the project asked adopts it by naming `<asker>:R1`
   in the row of an item. Where a request stands (asked, adopted, delivered, in use) is computed by
   `flow.py` from the two plans and from the tag in the asker's checkout. No file has two writers, and no
   state lives in an agent's memory.

## Why not

- **A global switch** (`flow mode corporate`): the wrong mode in the wrong repo opens a PR, or skips one,
  with nobody noticing.
- **Two sets of skills:** every fix would be made twice, and the two would drift.
- **A shared board or a memory file the three sessions write:** three writers on one file in a synced
  folder is the conflict the rule "one writer per checkout" exists to avoid.

## Consequences

- `flow.py` gains `--preset`, `--workspace`, `--inbox`, `--requests`, `--project`; the header shows the
  requests nobody adopted and the deliveries waiting to be taken.
- `R` joins `P` as a letter no project uses for its features.
- A delivery is seen only when the release that closed the item wrote its version in the item's row, and
  is checked against the asker's checkout only when the library tags its releases `v<version>`.
- Flow 0.2.0.
