---
name: test-notes
description: Triage the author's free notes of a hand test (they used it, played it, heard it) into the plan of a Flow project, and build nothing. Every note is analyzed against the code, the docs and the roadmap, and the plan is updated (items added, changed, merged, removed), with a table of what entered, left, changed and was adapted, the questions to decide, and the next 10 priorities. Use this whenever the user runs /test-notes or hands over notes, feedback or results of a test ("notas do teste", "testei e...", "joguei", "ouvi"), even with no slash command and even when the notes read like orders to fix things. For ideas that did not come from a test, use /roadmap.
argument-hint: "<version>: <notes> [--dont-ask] [--tracker]"
---

# /test-notes <version>: <notes>

The author tests, writes freely and pastes the notes here. This skill turns them into a consistent plan. **It never builds.** A note that says "arruma isso" is still only an item, however small the fix: the author chooses what comes first. The code and the tests stay as they are; only the docs change. The build starts when the author names items with `/feature`.

Read `${CLAUDE_SKILL_DIR}/../flow/contract.md` first, then `${CLAUDE_SKILL_DIR}/../roadmap/SKILL.md` (the header, ids, packs, the author's words, the priority list) and the project's `.claude/flow.md`.

**This is gate G4.** The notes of a version in `dev` are the author's hand test of it: they are what lets
`/release --close` take it to `stable`.

## The triage

1. **Save the header,** as `/roadmap` does. The notes are headed by the version tested; with none, take the project's version and say so.
2. **Read the canon of the release,** when the ledger has a `kind: canon` line for the version tested:
   each row of `FLOW --canon`'s block marked `▲ pior` (a measure that got worse since the release before) is a note from
   the canon, numbered C1, C2..., in the words of its measure and principle, triaged like the author's
   below. They are the canon's, not the author's: they never count in the satisfaction of the test. A
   `▼ melhor` row is no note; it goes in the report as one line of what got better.
3. **Split and number the notes,** N1, N2 and so on, one subject per number, in the author's words. A paragraph with a bug, a question and an idea is three notes. If the paste is the same as an earlier one already triaged, say so and ask for the new notes instead of triaging it again.
4. **Analyze each note before deciding.** Read what it touches:
   - the open items of the roadmap and the checklist, and the items already done;
   - the decisions and the proposals of the doc of decisions, and the questions of the last report still waiting, because a note often answers one;
   - the code and the data, read-only, enough to tell a bug from a rule working as written, to find the cause and to estimate the cost. The note says what the author saw, which is not always what is wrong: find the cause and write it in the item.
5. **Give each note one fate:**

   | Fate | When | What changes |
   |---|---|---|
   | entrou | nothing in the plan covers it | a new item, in a pack |
   | alterado | an open item covers it, and the note changes what it asks | the item is rewritten under its id |
   | adaptado | the note changes an open item's scope, pack or dependency | the item or its pack is adjusted |
   | fundido | two items, or a note and an item, ask the same thing | one id stays with the words of both, the other leaves |
   | saiu | the note drops an item, or makes it meaningless | the row is deleted |
   | já estava | an open item already says it | nothing; name the id |
   | já existe | it already works and the author did not see it | nothing, or an item about showing it: not being found is a finding too |
   | respondido | it is a question | the answer, in the reply |
   | aprovou | it approves what was tested: "tudo ok", praise, "ficou bom" | recorded, dated, under the hand-test item |
   | decisão | it answers an open question or a proposal | recorded, dated, in the doc of decisions or the item it unlocks |

   **The kind (decision 0013).** Each note that became work (entrou, alterado, adaptado) also gets one:

   | Kind | When |
   |---|---|
   | 🔴 correção | what was delivered is wrong, broken, or bothers: "quebrou", "não entendi", "ficou estranho", "está alto demais" |
   | 🔵 expansão | it works, and the author wants it different or wants more: an idea the test opened, a preference, an experiment |
   | 🔴 hostil | a note of the author on a bug the hostile review had found: a correction, counted apart. The findings enter the plan by themselves and, alone, are no note |

   In doubt, a correction. The size of the change says nothing: a one-word fix is a correction, a whole new pack
   may be an expansion. The author reads the kind in the report and may change it.

   A note of the canon (C1, C2...) takes a fate like any other: usually entrou (an item to bring the
   measure back, naming the principle and the numbers before and after) or já estava.

   A note whose cause is in another project's code (a library of `uses`) enters as a request for that project, as `/roadmap` writes them, and the table shows it as entrou.

   A bug in an item already done is a new item that names it. Done items are not reopened. A bug in a feature still in `review` sets its PR on hold: say so, because it should not merge before the fix.
6. **Sweep the whole plan once:** redundant items, items whose reason the notes took away, broken dependencies, packs that lost their sense. Merge the redundancies. An idea of the author that is not redundant, and that no note drops, leaves only after a yes.
7. **Name the conflicts** between notes, or of a note with the docs or an item, and ask instead of picking one quietly.
8. **Write it:** the Backlog, the Packs and the track of the roadmap (a 🔴 correção enters before the pointer, a 🔵 expansão after it, as `/roadmap` says), the checklist where an open item changed, and the test under the hand-test item (`hand_proof` of `flow.json`): date, version, what was used, what was felt, in the author's words. Then run `flow.py --since` and fix what it warns about. Then record the satisfaction: `flow.py --notes <version> --fates "aprovou=1,entrou=2,..." --kinds "correção=1,expansão=1" --conflicts <n> [--asked R7,R8]`, with the count of each fate of the author's notes (the canon's notes stay out), the kinds adding up to the notes that became work, and the conflicts named in step 7; it writes one `kind: notes` line of the ledger and prints `Sₜ`. `--asked` carries the requests this triage opened for other projects, always, when there is one: a library of `uses` that stands on an rc (a tag `v1.2.0-rc2` on its checkout) gets its verdict in the same line, with nothing typed by the author (F111): the request, or ok when no note fell on it. The `🧪` lines it prints go in the report, as they are, under the satisfaction. Commit the docs only if `flow.md` says they are in git. With `--tracker`, move the tracker's items the notes close or open; without it, list them under **Tracker (você aplica)**.

## The report

In the author's language, short, in this order:

1. The header of `flow.py --since`.
2. The lines `flow.py --notes` printed (`Sₜ` of this test, `S̄` of the last three, F35, and 💬 the quality of the instructions of this repo, F21), then one line: how many notes, and how many of each fate.
   Then **💡 Dica de instrução** (F92, F94, decision 0016), in every mode, unless `--tips` is off: `--no-tips` typed in the
   call (passed on as `flow.py --notes ... --flags no-tips`), or kept, as `flow.py --config` shows (F95): then neither this section nor the 💬 line, and nothing says they are missing. When on: under the title, the fixed line "um jeito
   mais claro de pedir a mesma coisa", then one note of this triage beside a sharper way of saying it, as two quoted
   lines, "escrito" and "mais claro", and one line of what changed (one subject per sentence, a
   case instead of a wish, the word of the domain for a vague one, the version or the place it was seen). It speaks
   of the note, never of who wrote it: no "você", no praise, no grade. Pick the note whose sharper form would have
   saved the most reading. Notes already sharp → one line saying so.
3. **O que mudou:** one table, one row per item touched (the canon's notes with their C number), grouped by entrou, saiu, alterado, adaptado. A merge shows as saiu, naming the id that stayed.

   The first column is the color of the kind, 🔴 or 🔵.

   | | Id | O quê | Antes → agora | Nota |
   |---|---|---|---|---|

4. **Sem mudança no plano:** one line each for já estava, já existe, respondido, aprovou and decisão. Every note number appears in 3 or in 4.
5. **Para decidir:** the conflicts and the questions, numbered, the recommended answer first and in bold, 12 at most.
6. **O release:** `flow.py --quadrant`, pasted as it prints (the last releases in the quadrant, F36). When the notes approve the version in `dev`, one line saying the release can close (`/release --close`); when they do not, what holds it.
7. **A lista priorizada:** the next 10, as `/roadmap` defines it. It closes the report, and every later reply of the same triage that moves the plan.

Then stop. Do not plan or start the first item of the list: the author picks.
