# 0001 · The shape of Flow

- **Status:** accepted
- **Date:** 2026-12-03

## Context

The author works with a coding agent on his own projects, with a small team, for clients, and inside a
company's process. He wants one set of skills that carries a change from an idea to a released version
in all of them, keeps the plan in his own words, and never acts in his name without being told to.

## Decision

1. **One contract** that every skill reads first; a project's `.claude/flow.md` wins over it for that
   project.
2. **release ⊃ pack ⊃ feature**, one model. A release is `planned` (unfolded from above) or `harvested`
   (cut from what was built), per release, not per project.
3. One state machine, `todo → doing → built → review → dev → done`, with `review` and `dev` skipped by a
   project with `ship: direct` or no integration branch.
4. Two branches: `dev` (integration) and `main` (stable). The hand test of the dev build is the gate to
   `main`. The user's merge is the approval unless a project requires a review.
5. Bare is the most conservative run; flags open one thing each.
6. A script, `flow.py`, reads the plan and git for every count and state; a ledger, written by it,
   records each closed batch. `/canon` reviews a repo's engineering.
7. The repo is `flow`, private, on the author's GitHub, until the process holds in more than one project.
   (Public since 2026-12-20: decision 0014.)

## Consequences

- A project keeps its plan in `docs/ROADMAP.md` and `docs/CHECKLIST.md`, and its settings in
  `.claude/flow.json`.
- A project chooses its own branch names and limits in `flow.json`.
