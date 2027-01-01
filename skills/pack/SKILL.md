---
name: pack
description: Cut the next release of a Flow project in packs, a few features that go together, each with an id, a name and a story, and say how to run them - in series by one agent, or at the same time. Bare it shows the table of the open release, a line for each pack, or proposes the cut when no release has one, and builds nothing; /pack yes writes the proposal in the plan, as the packs of the next release; with an id (/pack P1, or /pack [P1, P3]) it runs that pack, by /feature; /pack P1 --show opens it, the graph of its features and its story, and builds nothing. Use when the user runs /pack or /pack P1, or asks, in any language, which packs the release has and which comes next, how to group the next features, what can run in parallel, for a batch to hand to an agent, or to run a pack just proposed.
argument-hint: "[new | yes | P1 | [P1, P3] | P1 --show] [--delegate | --subagents] [the flags of /feature]"
---

# /pack [new | yes | P1 | [P1, P3]] [--delegate | --subagents]

Read `${CLAUDE_SKILL_DIR}/../flow/contract.md` first, then the project's `.claude/flow.md`. The author wants one yes for a
few features in place of one for each (F213). Same interface as `/feature`: with ids it builds them; bare, `/feature` takes the
next one and `/pack` organizes. A pack is a row of the roadmap, and `P1` is that row only (decision 0030): the packs of a release stay
as they are until it closes. `FLOW` is `python "${CLAUDE_SKILL_DIR}/../flow/scripts/flow.py"`.

## Bare: the table of the release

**`FLOW --pack`** prints the table of the open release (F232): a line for each pack, with its state, what the author gets, how much is
built, what it waits for, and what to type next on the last line. Paste it as it prints and stop: the table is of the script, never drawn by hand.
It printed JSON (`candidates`) → no release has packs yet: propose, below, and step 1 is done.

## `new`, or no release cut: propose

It builds nothing, writes nothing in the plan, and never starts what it proposes.

1. **`FLOW --pack new`:** the next features that no open release took, in the order of the plan, with the words of each and what it waits for. `held` →
   it is out already: do not read for it. None → say so, `FLOW --next`, stop.
2. **Read the code, lightly:** for each of the others, which files of the project it will have to change. Search for the
   names its words use and open what they point to; a file that will be created counts, by the path it will have. Tests
   count; the plan, the version and the changelog do not (the session that closes the batch writes them). In doubt between
   two files, name both; a folder (`game/stage`) when it is most of it. When the words of a feature hold an open question
   that only the author can answer, and the feature cannot start without it, it is on hold: the question, in one line.
   A feature whose work is to open agents (to try one, to compare them) takes `"opens_agents": true` beside its files: a
   delegated agent may open none, so the session builds it, in a pack by itself. One that came with it is marked 🤖 in the plan already.
3. **The cut is of the script,** never yours. One call, with an entry for each feature that is not `held`:

   ```bash
   FLOW --pack - --flags <delegate or subagents, when typed> <<'END_OF_THE_FILES'
   {"F1": {"files": ["src/a.py", "tests/test_a.py"]}, "F2": {"hold": "which format?"}}
   END_OF_THE_FILES
   ```

   Without a flag typed, leave `--flags` out. A project whose `flow.md` says one writer → `"one_writer": true` beside the
   entries, in both calls: then nothing is proposed at the same time, and the screen says why. It gives the packs back (`blocks`), each with its story in blank and `why` its features
   go together, and the `release` they are for. A refusal says what is missing: complete it.
4. **Name each pack and tell its story** (F218), for someone who does not remember an id: the same call again, the same
   entries plus `"blocks"`, the list it gave with each blank filled, in the language of the project, `"release"`, the name of the release (what
   the author will see, no number; a name it gave back stays), and `"sees"`, one sentence of it. A `name` that came filled is of a pack
   already in the plan:

   | Field | What it says |
   |---|---|
   | `icon` | one emoji of the subject |
   | `name` | the result, as the author would say it, 40 letters at most: "New music styles", never "Changes in the audio module" |
   | `what` | what it is, one sentence of everyday words, no file and no id |
   | `first` | the order inside: "starts by X, then Y", with why when it is not obvious. What the block waits for is written by the script |
   | `end` | what the author has or can do when it is over, that they cannot today |
   | `test` | the one test by hand at its end, "do X; Y should happen", in the words of someone who uses it |

   A **pack** is a block; a **pipeline** is a way to run them all, a list of commands with a letter, `A`, `B` (F228). The script marks
   one pipeline. When what you read asks for another, add `"recommend"` (`mixed`, `subagents` or `delegate`,
   one the first screen would list) and `"because"`, the reason in one short line: the mark and the end change together.
5. **Paste what it prints, as it prints, and stop.** All of it is there: the graph (`──►` needs the one before ready, `┄┄►` only
   touches the same files), the stories, the pipelines, and the one suggestion, on the last line (F222). Write nothing after it, and no
   other recommendation before: two on one screen, and nobody knows which one holds.

## `yes`: the cut goes into the plan

`/pack yes`, or a yes in any words to the proposal on the screen → `FLOW --pack yes`. It writes the packs, their stories and the
release in the roadmap, and nothing else; paste what it prints. Commit it as the project commits its plan. Text that changes the proposal →
the second call again, with the change.

## `P1 --show`: open a line

`FLOW --pack P1 --show`, pasted as it prints (F233): the graph of its features, the story the plan has of it, what it waits for, what to
type next. It builds nothing: stop there.

## With ids: run

`/pack P1`, `/pack [P1, P3]`, and the flags of `/feature`. **Typing it is the yes** (F224): no question, no stop at the plan.

1. `FLOW --pack P1,P3 --flags <the flags typed, by comma> --effort <level> --high <station>`, the last three only when typed. A flag typed wins
   over the form proposed. A refusal (built, underway, waiting, not in the plan yet, two that cannot run together, a number that was another pack, the letter of a whole pipeline) is relayed as it prints,
   and nothing runs.
2. Say in one line what starts, by the names of `packs`, and invoke the skill `/feature` with the text of `run`, as if the author had typed it. Its split (`FLOW --split`)
   reads `split`, given here, instead of reading the code again for the files; null → nobody foresaw them, and `/feature` reads.
   What the review finds enters the rows of the features: the cut stays as it is.
3. **The report ends with the table** (F232): `FLOW --pack`, run after the plan is updated and pasted as it prints, in place of the next command
   `/feature` would give. Its line is done and the next one is marked, by the pipeline the author follows (F228); it is not run: the author
   tests and types it. A pack of no open release → end as `/feature` does.

## Always

- **In this folder one pack runs at a time:** two sessions building in the same checkout step on each other. What runs at
  the same time goes in one call, with `--subagents`.
- `--delegate` and `--subagents` typed together → ask which of the two.
