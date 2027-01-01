---
name: test-notes
description: Triage the author's free notes of a hand test (they used it, played it, heard it) into the plan of a Flow project, and build nothing. Every note is analyzed against the code, the docs and the roadmap, and the plan is updated (items added, changed, merged, removed), with a table of what entered, left, changed and was adapted, the questions to decide, and the next 10 priorities. Use this whenever the user runs /test-notes or hands over notes, feedback or results of a test ("notes of the test", "I tested it and...", "I played it", "I heard it", in any language), even with no slash command and even when the notes read like orders to fix things. For ideas that did not come from a test, use /roadmap.
argument-hint: "[<version>: <notes>] [--dont-ask] [--tracker]"
---

# /test-notes <version>: <notes>

The author tests, writes freely and pastes the notes here. This skill turns them into a consistent plan. **It never builds.** A note that says "fix this" is still only an item, however small the fix: the author chooses what comes first. The code and the tests stay as they are; only the docs change. The build starts when the author names items with `/feature`.

Read `${CLAUDE_SKILL_DIR}/../flow/contract.md` first, then `${CLAUDE_SKILL_DIR}/../roadmap/SKILL.md` (the header, ids, packs, the author's words, the priority list) and the project's `.claude/flow.md`.

**This is gate G4.** The notes of a version in `dev` are the author's hand test of it: they are what lets
`/release --close` take it to `stable`.

## The triage

1. **Save the header,** as `/roadmap` does. Then **collect the loose notes** (F212): `flow.py --note --json` gives those the
   author kept with `/note`, each with its `id`, its time and the version it was written at. They are triaged with what was
   typed now, as notes of this same test; bare `/test-notes` triages them alone. None waiting and nothing typed → say so and
   stop. A note written at an older version may be about something fixed since: check before making it an item. The notes are headed by the version tested; with none, take the project's version and say so.
2. **Read the canon of the release,** when the ledger has a `kind: canon` line for the version tested:
   each row of `FLOW --canon`'s block marked `▲ worse` (a measure that got worse since the release before) is a note from
   the canon, numbered C1, C2..., in the words of its measure and principle, triaged like the author's
   below. They are the canon's, not the author's: they never count in the satisfaction of the test. A
   `▼ better` row is no note; it goes in the report as one line of what got better.
3. **Split and number the notes,** N1, N2 and so on, one subject per number, in the author's words. A paragraph with a bug, a question and an idea is three notes. If the paste is the same as an earlier one already triaged, say so and ask for the new notes instead of triaging it again.
4. **Analyze each note before deciding.** Read what it touches:
   - the open items of the roadmap and the checklist, and the items already done;
   - the decisions and the proposals of the doc of decisions, and the questions of the last report still waiting, because a note often answers one;
   - the code and the data, read-only, enough to tell a bug from a rule working as written, to find the cause and to estimate the cost. The note says what the author saw, which is not always what is wrong: find the cause and write it in the item.
5. **Give each note one fate:**

   | Fate | When | What changes |
   |---|---|---|
   | added | nothing in the plan covers it | a new item, in a pack |
   | changed | an open item covers it, and the note changes what it asks | the item is rewritten under its id |
   | adapted | the note changes an open item's scope, pack or dependency | the item or its pack is adjusted |
   | merged | two items, or a note and an item, ask the same thing | one id stays with the words of both, the other leaves |
   | removed | the note drops an item, or makes it meaningless | the row is deleted |
   | already planned | an open item already says it | nothing; name the id |
   | already there | it already works and the author did not see it | nothing, or an item about showing it: not being found is a finding too |
   | answered | it is a question | the answer, in the reply |
   | approved | it approves what was tested: "all good", praise, "it came out well" | recorded, dated, under the hand-test item |
   | decision | it answers an open question or a proposal | recorded, dated, in the doc of decisions or the item it unlocks |

   **The kind (decision 0013).** Each note that became work (added, changed, adapted) also gets one:

   | Kind | When |
   |---|---|
   | 🔴 correction | what was delivered is wrong, broken, or bothers: "it broke", "I did not get it", "it looks odd", "it is too loud" |
   | 🔵 expansion | it works, and the author wants it different or wants more: an idea the test opened, a preference, an experiment |
   | 🔴 hostile | a note of the author on a bug the hostile review had found: a correction, counted apart. The findings enter the plan by themselves and, alone, are no note |

   In doubt, a correction. The size of the change says nothing: a one-word fix is a correction, a whole new pack
   may be an expansion. The author reads the kind in the report and may change it.

   **A small 🔵 goes with the corrections** (F258, decision 0033): when these same notes ask for a correction, it is built in
   their round and tried in the next test. **Small:** one thing added to what was just tried, said in one sentence with no "and",
   that asks the author nothing and needs nothing new (a sound when the pair matches). In doubt, or with no correction, it
   goes to the next plan. It stays 🔵, and never holds a release.

   A note of the canon (C1, C2...) takes a fate like any other: usually added (an item to bring the
   measure back, naming the principle and the numbers before and after) or already planned.

   A note whose cause is in another project's code (a library of `uses`) enters as a request for that project, as `/roadmap` writes them, and the table shows it as added.

   An item with a ✋ (F259; contract, section 4) is not finished by an approval, only by their word that it happened: a decision.

   A bug in an item already done is a new item that names it. Done items are not reopened. A bug in a feature still in `review` sets its PR on hold: say so, because it should not merge before the fix.
6. **Sweep the whole plan once:** redundant items, items whose reason the notes took away, broken dependencies, packs that lost their sense. Merge the redundancies. An idea of the author that is not redundant, and that no note drops, leaves only after a yes.
7. **Name the conflicts** between notes, or of a note with the docs or an item, and ask instead of picking one quietly.
8. **Write it:** the Backlog, the Packs and the track of the roadmap (a 🔴 correction and a small 🔵 of its round enter before the pointer and in a pack of this release, any other 🔵 after it, as `/roadmap` says; the notes that approve with no correction send an idea of the round still open back, after the pointer and out of the release), the checklist where an open item changed, and the test under the hand-test item (`hand_proof` of `flow.json`): date, version, what was used, what was felt, in the author's words. Then run `flow.py --since` and fix what it warns about. Then record the satisfaction: `flow.py --notes <version> --fates "approved=1,added=2,..." --kinds "correction=1,expansion=1" --conflicts <n> [--round F8] [--ideas F9] [--asked R7,R8] [--loose <ids>]`, with the count of each fate of the author's notes (the canon's notes stay out), the kinds adding up to the notes that became work, and the conflicts named in step 7; `--round` names the items of this release its corrections became, new or changed: they are built next, before any remedy (F257), and `--ideas` the small ideas that go with them; `--loose` names every loose note this
   triage took, by its `id`: only then do they stop waiting, and one that arrived meanwhile stays for the next. It writes one `kind: notes` line of the ledger and prints `Sₜ`. `--asked` carries the requests this triage opened for other projects, always, when there is one: a library of `uses` that stands on an rc (a tag `v1.2.0-rc2` on its checkout) gets its verdict in the same line, with nothing typed by the author (F111): the request, or ok when no note fell on it. The `🧪` lines it prints go in the report, as they are, under the satisfaction. Commit the docs only if `flow.md` says they are in git. With `--tracker`, move the tracker's items the notes close or open; without it, list them under **Tracker (you apply)**.
9. **Keep the case that was played** (F234), only in a project with `.claude/flow-cases.json`: what the author says they used
   ("I played Ana, the smith") → `flow.py --case <version> <<'END_OF_THE_CASES'`, then the list as JSON, `[{"character": "Ana", "job":
   "smith"}]`, one entry per case played, and `END_OF_THE_CASES`. The names are those of the file; a case said in part is kept in
   part; a refusal says the names there are: fix the entry when it is clear which one was meant. Never guess a case nobody said.
   A case that broke something → a call of its own with `--broke <ids>`, the items step 8 wrote for it (or the open one it fell on): the
   die brings it back when they are in `dev` (F235). A case somebody else played → a call of its own with `--player`.
   Nothing said → the report asks in one line, right before the priority list, "which case did you play?", with the names of what varies; it
   holds nothing, and the answer, in any later message, is kept by the same call.

## The report

In the author's language, short, in this order:

1. The header of `flow.py --since`.
2. The lines `flow.py --notes` printed (`Sₜ` of this test, `S̄` of the last three, F35, and 💬 the quality of the instructions of this repo, F21), then one line: how many notes, and how many of each fate.
   Then **💡 Instruction tip** (F92, F94, decision 0016), in every mode, unless `--tips` is off: `--no-tips` typed in the
   call (passed on as `flow.py --notes ... --flags no-tips`), or kept, as `flow.py --config` shows (F95): then neither this section nor the 💬 line, and nothing says they are missing. When on: under the title, the fixed line "a clearer way
   to ask for the same thing", then one note of this triage beside a sharper way of saying it, as two quoted
   lines, "written" and "clearer", and one line of what changed (one subject per sentence, a
   case instead of a wish, the word of the domain for a vague one, the version or the place it was seen). It speaks
   of the note, never of who wrote it: no "you", no praise, no grade. Pick the note whose sharper form would have
   saved the most reading. Notes already sharp → one line saying so.
3. **What changed:** one table, one row per item touched (the canon's notes with their C number), grouped by added, removed, changed, adapted. A merge shows as removed, naming the id that stayed.

   The first column is the color of the kind, 🔴 or 🔵, and 🔵 ⏩ for a small idea that entered the round. Under the table, when
   there is one: which ideas go in this round, and that the author may take any out.

   | | Id | What | Before → now | Note |
   |---|---|---|---|---|

4. **No change to the plan:** one line each for already planned, already there, answered, approved and decision. Every note number appears in 3 or in 4.
5. **To decide:** the conflicts and the questions, numbered, the recommended answer first and in bold, 12 at most.
6. **The release:** `flow.py --quadrant`, pasted as it prints (the last releases in the quadrant, F36). When the notes approve the version in `dev`, one line saying the release can close (`/release --close`); when they do not, what holds it. When `flow.py --next` says the doctor holds the close (🛑), say that the close will ask for the author's explicit yes: the header is silent about it once the remedy was accepted.
7. **The priority list:** the next 10, as `/roadmap` defines it. It closes the report, and every later reply of the same triage that moves the plan.

Then stop. Do not plan or start the first item of the list: the author picks.
