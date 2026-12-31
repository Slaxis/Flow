---
name: checklist
description: Show where the plan of a Flow project stands, read-only - the piles and the next 10 priorities, one release, one pack, one feature, or a batch of features as /feature would take it - to help pick what to build. Use when the user runs /checklist or /checklist <release|pack|id|[ids]>, asks what is next, what is left, what is done, where a feature or a release stands, or which features to pick.
argument-hint: "[release | pack | id | [ids]]"
---

# /checklist

Only reads: it never edits the plan. Read `${CLAUDE_SKILL_DIR}/../flow/contract.md` and the project's
`.claude/flow.md`; the priority list is the one of `${CLAUDE_SKILL_DIR}/../roadmap/SKILL.md`.
`FLOW` is `python "${CLAUDE_SKILL_DIR}/../flow/scripts/flow.py"` (`FLOW --json` gives every state).

| Call | Shows |
|---|---|
| `/checklist` | `FLOW` (the piles, the open releases, the pointer), what is `doing`, and the next 10: with a track, `FLOW --leap` (it is read, never written here); with none, the priorities with their bar |
| `/checklist <release>` | `FLOW --pack "<release>"`, pasted as it prints: the table of `/pack`, a line for each pack. Then what blocks it from closing (features not in `dev`, the hand test) |
| `/checklist P57` or a pack's name | `FLOW --pack P57 --show`, pasted as it prints: its features in build order and what each waits for, how many are done, its story, its release |
| `/checklist A4` | that feature: its words, state, branch and PR when it has them, pack, release, what it depends on, what waits on it, its proof |
| `/checklist [A4, C2, A9]` | that batch as `/feature` would take it: the build order by dependency, what each waits for, the size of the whole and, when the project sets a `size`, what would split it in two |

Tell them apart by shape: `P` and a number, or a name matched without accents or case, is a pack; a name
in the Releases table is a release; a letter of `flow.json`'s `ids` and a number is a feature; brackets
are a batch.

For every open item, say what it waits for: an item, a PR, the hand test, a request to another project
(`FLOW --requests` says where it stands), or a question of the author (quote it). In a workspace, the
bare call also shows `FLOW --inbox` when it is not empty. A feature that does not exist: say so and offer `/roadmap`. Close with `FLOW --next`.
