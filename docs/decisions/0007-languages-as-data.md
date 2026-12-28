# 0007. The canon reads a language from data

[D] 2026-12-13 · the author, after asking whether each new language would need its own code.

**The rule.** Almost all of Flow knows no language: the process, the plan, the ledger (git counts lines)
and, in the canon, size, tokens, hotspots and duplication. One question depends on the language: *which
files does this file depend on?* From it come the closure of context (C4, C5), the cycles, the reach of
the tests and the dead code. It is answered in three layers:

1. **For every file:** what changes together in the history (`history.cochange_code`,
   `cross_package_commit_ratio`), over source files, in any language.
2. **A language is a data file**, `skills/canon/languages/<name>.json`: its extensions, its tests, its
   comments and strings, how it declares a name, how it points at a path, where a function starts. One
   engine builds the graph, the functions and the test cases from it. GDScript and JS/TS are the first
   two; JS/TS gives the same graph it gave as code (a test keeps the old code as the oracle).
3. **Code only where data cannot say it:** Python keeps the `ast`, which is exact.

**Detected, not asked.** The canon uses the language files whose extensions the repo has; every file
ships with Flow (they are a few lines each). A project brings its own, or fixes one of Flow's, in
`.claude/canon/languages/`, with no new Flow version. Under the `name` of one of Flow's it writes only the blocks that
change, and `null` takes a block out (F188, [D] 2026-12-25 "mudar só o que escreve"): the rest keeps following Flow.

**Links by id** (F196). [D] 2026-12-27 · "separa o que é Flow, o que é Godot" and what is of a library. Each layer says only what it knows:
Flow, how to follow a link; the language's file, what the language itself links; the library, its own habits, such as an
id that is the folder and the name of a file; the project, its exceptions. The block `ids` follows an id cited in the code to
its file, and through the JSON that declares it to what that declaration cites. A library passes on only the blocks it
lists in `shared`: where its autoloads are is its own business. Without the block no number moves. Measured on a game of the
author whose suite runs every file: reach by the tests 51% → 91%, dead-code candidates 68 → 8, modules in cycles
5 → 27: the missing links hid problems too.
Capitals and underscores do not count between an id and its file, nor between an id and its declaration in the data (F198): `Mechanic.GrowUp` is `mechanic/grow_up.gd`.
Two files that only the underscore tells apart → the one written as the id. [P] Ignored on both sides instead of turning
CamelCase into underscores, as asked: the same links in every copy measured, and a name with a number (`w4_form`,
`battle_fight_2_4`) does not come back from CamelCase. Measured on three games of the author moved to such ids: files found by
id 146 → 217, 62 → 77 and 8 → 10, no link lost.

**Left out, on purpose.** Godot scenes (`.tscn`) are data, not code: a scene that ties two scripts makes
no edge. A scene, resource or `project.godot` that names a script keeps it out of the dead-code list.
