---
name: pack
description: Organize the next features of a Flow project in packs, a few that go together, each with an id, a name and a story, and say how to run them - in series by one agent, or at the same time. Bare it only proposes and builds nothing; with an id (/pack P1, or /pack [P1, P3]) it runs that pack, by /feature. Use when the user runs /pack or /pack P1, or asks, in any language, how to group the next features, what can run in parallel, for a batch to hand to an agent, or to run a pack just proposed.
argument-hint: "[P1 | [P1, P3]] [--delegate | --subagents] [the flags of /feature]"
---

# /pack [P1 | [P1, P3]] [--delegate | --subagents]

Read `${CLAUDE_SKILL_DIR}/../flow/contract.md` first, then the project's `.claude/flow.md`. The author wants one yes for a
few features in place of one for each (F213). Same interface as `/feature`: with ids it builds them; bare, `/feature` takes the
next one and `/pack` organizes. The packs here, `P1`, `P2`, are of the last proposal, kept on this machine, out of git, until the next `/pack`; a pack
of the roadmap is another thing, the features of one theme, and its `P1` is never meant in this skill. `FLOW` is `python "${CLAUDE_SKILL_DIR}/../flow/scripts/flow.py"`.

## Bare: propose

It builds nothing, changes no file of the repo, and never starts what it proposes.

1. **`FLOW --pack`:** the next features, in the order of the plan, with the words of each and what it waits for. `held` →
   it is out already: do not read for it. None → say so, `FLOW --next`, stop.
2. **Read the code, lightly:** for each of the others, which files of the project it will have to change. Search for the
   names its words use and open what they point to; a file that will be created counts, by the path it will have. Tests
   count; the plan, the version and the changelog do not (the session that closes the batch writes them). In doubt between
   two files, name both; a folder (`game/stage`) when it is most of it. When the words of a feature hold an open question
   that only the author can answer, and the feature cannot start without it, it is on hold: the question, in one line.
   A feature whose work is to open agents (to try one, to compare them) takes `"opens_agents": true` beside its files: a
   delegated agent may open none, so the session builds it, in a pack by itself.
3. **The cut is of the script,** never yours. One call, with an entry for each feature that is not `held`:

   ```bash
   FLOW --pack - --flags <delegate or subagents, when typed> <<'END_OF_THE_FILES'
   {"F1": {"files": ["src/a.py", "tests/test_a.py"]}, "F2": {"hold": "which format?"}}
   END_OF_THE_FILES
   ```

   Without a flag typed, leave `--flags` out. A project whose `flow.md` says one writer → `"one_writer": true` beside the
   entries, in both calls: then nothing is proposed at the same time, and the screen says why. It gives the packs back (`blocks`), each with its story in blank and `why` its features
   go together. A refusal says what is missing: complete it.
4. **Name each pack and tell its story** (F218), for someone who does not remember an id: the same call again, the same
   entries plus `"blocks"`, the list it gave with each blank filled, in the language of the project:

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

## With ids: run

`/pack P1`, `/pack [P1, P3]`, and the flags of `/feature`. **Typing it is the yes** (F224): no question, no stop at the plan.

1. `FLOW --pack P1,P3 --flags <the flags typed, by comma> --effort <level> --high <station>`, the last three only when typed. A flag typed wins
   over the form proposed. A refusal (built, changed, waiting, two that cannot run together, no proposal, the letter of a whole pipeline) is relayed as it prints,
   and nothing runs.
2. **Check the name.** `packs` says which ones they are. When this conversation showed another proposal last, and the names are not
   those (somebody ran `/pack` outside this conversation), say so, show the names and ask: here the yes was for something else.
3. Say in one line what starts, by name, and invoke the skill `/feature` with the text of `run`, as if the author had typed it. Its split (`FLOW --split`)
   reads `split`, given here, instead of reading the code again for the files.
4. **The next step** (F228). Keep `next` in the log of the batch. The report ends with its `call` and the names of its `packs`, in place of the
   next command `/feature` would give, and it is not run: the author tests and types it. `next` is null → say that the pipeline is over,
   and end as `/feature` does. A feature of this pack that was not built → say it before the command: what waits for it will be refused.

## Always

- **In this folder one pack runs at a time:** two sessions building in the same checkout step on each other. What runs at
  the same time goes in one call, with `--subagents`.
- `--delegate` and `--subagents` typed together → ask which of the two.
