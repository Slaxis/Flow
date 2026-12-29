---
name: pack
description: Propose the next blocks of a Flow project to build, each a few features that go together, with the command ready to copy - in series for one agent (--delegate) or at the same time (--subagents). It builds nothing. Use when the user runs /pack, or asks, in any language, how to group the next features, what can run in parallel, or for a batch to hand to an agent.
argument-hint: "[--delegate | --subagents]"
---

# /pack [--delegate | --subagents]

Read `${CLAUDE_SKILL_DIR}/../flow/contract.md` first, then the project's `.claude/flow.md`. The author wants one yes for a
few features in place of one for each (F213). This skill reads and proposes: it **never runs the command** it prints, and
changes no file. A block is worked out again at each call and written nowhere; a pack of the roadmap is another thing, the
features of one theme. `FLOW` is `python "${CLAUDE_SKILL_DIR}/../flow/scripts/flow.py"`.

1. **`FLOW --pack`:** the next features, in the order of the plan, with the words of each and what it waits for. `held` →
   it is out already: do not read for it. None → say so, `FLOW --next`, stop.
2. **Read the code, lightly:** for each of the others, which files of the project it will have to change. Search for the
   names its words use and open what they point to; a file that will be created counts, by the path it will have. Tests
   count; the plan, the version and the changelog do not (the session that closes the batch writes them). In doubt between
   two files, name both; a folder (`game/stage`) when it is most of it. When the words of a feature hold an open question
   that only the author can answer, and the feature cannot start without it, it is on hold: the question, in one line.
   A feature whose work is to open agents (to try one, to compare them) takes `"opens_agents": true` beside its files: a
   delegated agent may open none, so the session builds it, in a block by itself.
3. **The cut is of the script,** never yours. One call, with an entry for each feature that is not `held`:

   ```bash
   FLOW --pack - --flags <delegate or subagents, when typed> <<'END_OF_THE_FILES'
   {"F1": {"files": ["src/a.py", "tests/test_a.py"]}, "F2": {"hold": "which format?"}}
   END_OF_THE_FILES
   ```

   Without a flag typed, leave `--flags` out. A project whose `flow.md` says one writer → `"one_writer": true` beside the
   entries, in both calls: then nothing is proposed at the same time, and the screen says why. It gives the blocks back, each with its story in blank and `why` its features
   go together. A refusal says what is missing: complete it.
4. **Name each block and tell its story** (F218), for someone who does not remember an id: the same call again, the same
   entries plus `"blocks"`, the list it gave with each blank filled, in the language of the project:

   | Field | What it says |
   |---|---|
   | `icon` | one emoji of the subject |
   | `name` | the result, as the author would say it, 40 letters at most: "New music styles", never "Changes in the audio module" |
   | `what` | what it is, one sentence of everyday words, no file and no id |
   | `first` | the order inside: "starts by X, then Y", with why when it is not obvious. What the block waits for is written by the script |
   | `end` | what the author has or can do when it is over, that they cannot today |

   Paste what it prints, as it prints, every block of it: the graph (`──►` needs the one before ready, `┄┄►` only touches
   the same files), the stories, and the strategies that fit here, the recommended one first (F219). The story comes before the ids, which stay only in the command to copy.
5. **Under it, one line for each block, by its name:** 🏄 the one test by hand at its end, "do X; Y should happen", in the words of
   someone who uses it.
6. **Say which strategy you would take, and stop:** the one marked ✅, with the reason in one line, or another when what you
   read asks for it, said as yours. The first command of it alone on the last line: the author typing it is the yes. Say in one line that the files are a forecast, made before building.

- **In this folder one block runs at a time:** two sessions building in the same checkout step on each other. What runs at
  the same time goes in one call, with `--subagents`.
- `--delegate` and `--subagents` typed together → ask which of the two.
