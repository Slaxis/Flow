---
name: leap
description: Move the pointer of the release along the track of a Flow project and build up to it - every open feature between here and the id, with what they depend on, one by one or all at once by the project's mode, until the release is composed and waits for the hand test. Bare, it shows the track and where the pointer stands. Use when the user runs /leap or /leap <id>, asks to build everything up to a feature, to jump or go ahead to a feature, to move the pointer of the release forward or back, or says, in any language, "go up to F71", "build everything up to", "jump to".
argument-hint: "[id] [--dont-ask] [--effort low|medium|high] [--verify] [--subagents [max]] [--no-hostile] [--high <station>]"
---

# /leap [id]

Read `${CLAUDE_SKILL_DIR}/../flow/contract.md` first, then the project's `.claude/flow.md`. `/leap` is a way of calling
`/feature`: it chooses what to build, `/feature` builds it, by all its rules (decision 0018). `FLOW` is
`python "${CLAUDE_SKILL_DIR}/../flow/scripts/flow.py"`.

The author works in two moves: **leap**, a block of features built in a row, and **adjust**, their hand test and the
corrections it asks. The pointer says how far this release goes.

## Bare

`FLOW --leap`, pasted as it prints: what is left up to the pointer, what comes after, what it may cost. Then stop.
No track in the plan (`no track`) → offer `/roadmap`, which writes the order.

## With an id

1. `FLOW --leap <id>`, with `--flags <the flags typed>` `--effort <level>` and `--high <station>` when the author typed them. It moves the
   pointer (one line of the roadmap) and prints the stretch, its estimated energy and the command that builds it. A
   refusal is relayed as it prints: nothing was written. The pointer may go **back**: what was not built leaves this
   release and stays on the track; what is in `dev` stays in it. Say which, in one line.
2. **Then by the mode** (`--json` gives `step`: `run`, `then`, `stop`):
   - **`manual`:** one feature at a time, each with its approval and its build. `/feature <the first>`: its plan, then
     stop. The author's yes (`/f`, "ok") builds it and closes its batch, and the same reply carries, under the
     report, **the plan of the next one** of the stretch, so there is one stop per feature. The author may try what was
     built before the yes. Text instead of a yes changes that plan, or is a note of what they tried (`/test-notes`).
   - **`manual` with `--dont-ask`:** the whole stretch, with no stop.
   - **`semi`:** the plan of the whole stretch, one yes (`/flow yes`), and then all of it. `--dont-ask` is that yes.
   - **`auto`:** shows the plan of the stretch and builds it.
3. **At the pointer:** the release is composed (`/feature --release`, in the same command when the stretch is built at
   once) and waits for the hand test. Only that test closes it: an approval in the middle of the way approves a plan, never the
   release. Its corrections, with the small ideas of the same notes, enter before the pointer and are the next step; its other expansions go after it.

A stretch built at once is one batch per feature or per few that only make sense together, each merged into the
integration branch before the next starts, so a stop in the middle loses nothing: `/leap` again goes on from there.
It stops where `/feature` stops: red tests, a conflict, a decision with no safe default. A feature that waits for
another project or for a question of the author stops the leap there: say so before starting, when the plan is shown.

## Never

`/leap` writes the pointer and no other place of the track (the order is of `/roadmap` and `/test-notes`). It does not
publish: `--act` is of `/release` and `/pr`.
