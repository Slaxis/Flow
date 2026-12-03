# 0003 · The size of a feature is a preset field; indie has none

- **Status:** accepted
- **Date:** 2026-12-03

## Context

The contract capped every feature at 1000 lines (1500 with a yes) and split anything bigger before the
build. In an indie project this split a single idea in two: the test net of Engine (a runner and its
suites) came out as `T16a` and `T16b` only to fit the number. The author: "aqui no indie oq importa é a
feature e nao o tamanho. o tamanho eh mais quando o flow corporate impoe tamanho de PR".

## Decision

1. **A feature is cut by the idea, never by its lines.** The lines are measured and reported.
2. **`size` is a field of the preset, like `ship` and `review`.** `client`, `team` and `corporate` keep
   `{"ok": 1000, "max": 1500}`, because someone reads their PRs or a process imposes the size; `indie` has
   none. A project may add or drop it in its `flow.json`.
3. Every rule that splits or stops on size (the plan, the build, `/pr`, the unfold of `/roadmap`, the
   batch view of `/checklist`, the stop of `--dont-ask`) applies only when the project sets one.

## Consequences

- An indie project initialised before this keeps the `size` it was given: drop it from its `flow.json`.
- A commit is still one step that reads alone; only its line count stops deciding anything.
