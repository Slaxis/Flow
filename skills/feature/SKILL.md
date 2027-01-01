---
name: feature
description: Plan, then build, one feature or a batch of features of a Flow project by their ids, moving them from todo to built - the code, the tests, the docs and the plan together, on a feature branch, cut by the idea (and PR-sized where the project sets a size). It first presents the plan and waits for the author's answer (unless --dont-ask). With ship "direct" it also closes the batch as a version (bump, build); the batch waits in dev until --release composes the release and asks for its hand test. Use when the user runs /feature <id> or /feature [A1, ..., An], asks to implement, build or change an item of the plan, says "do this" or "go" about one, in any language, or picks items of /checklist. Flags - --dont-ask, --release, --delegate, --subagents, --verify, --act.
argument-hint: "<id> | [A1, ..., An] [--dont-ask] [--release] [--delegate] [--subagents [max]] [--verify] [--no-hostile] [--high <station>] [--act]"
---

# /feature <id> | [A1, ..., An]

Read `${CLAUDE_SKILL_DIR}/../flow/contract.md` first, then the project's `.claude/flow.md`: it holds what
this file leaves to the project (where the code and the rules live, how behavior is written, the
validation, the measurement, the version files, the build, the commit policy, the recipe for
`--subagents`, the closing report), and wins when the two disagree.

With no id, take the first of the track (`FLOW --leap`), or of the priority list (`/roadmap`) when there is none. A feature leaves the idea working in the
code, in the doc of decisions and in the plan at once. A list is a **batch**: one plan, one answer, one
report, built in the order given (a feature that waits for another of the list runs after it).

`FLOW` below is `python "${CLAUDE_SKILL_DIR}/../flow/scripts/flow.py"`. `FLOW --config` says which flags hold here
when the author types none (contract, section 3); one it shows on counts as typed. `FLOW --engine`, with the `--effort`,
the `--flags` and the `--high` typed, says what each of the five stations of a build runs in this call (F206): how many,
what they see, the angle, how they join. Obey its table; do not work it out from the word of the effort. A setting it says is
not built yet is not run, nor imitated: say so in one line of the report.

**`--high <station>`** (`attack` or `check` today; several times for several) raises one station to its whole setting of high, in this
call only: it is never kept. A refusal is relayed as it prints. Flow raises no station by itself: where the change asks for it (a file of
`core`, a data format, what others depend on), the plan suggests it in one line, with the command.

## Before the plan

- `git status`: tracked changes that are not yours → stop and ask (another session may own them).
- `FLOW` for the header; `FLOW --sync` when there is an integration branch.
- **A closed version that is not kept goes first** (F256; `FLOW --next` says so). With no remote, `FLOW --keep` now, and its line opens the report; a refusal stops
  here. With a remote, say it in one line with the author's command, and go on only when they asked for this feature by name.
- **Back-pressure:** the `built` pile at its limit → say so and suggest `/pr` first; build only if the
  author insists.
- **Another project's code stays as it is.** A path of `uses` in `flow.json` is read-only here. When the
  feature needs a change there, the plan says so under **To decide**, as a request for that project
  (`/roadmap` records it), and the feature waits for it or is built around it.
- Each id must exist in the backlog or the checklist; an unknown one is recorded first, as `/roadmap`
  does. A suggestion `S2` of an earlier report is recorded the same way, and planned under its new id. One with a ✋ is not built: say what
  it waits for from the author (F259). A part of a feature that only they can do is such an item, never a step of `done`.

## Part 1: the plan (gate G0)

1. **Read before planning:** the code each item touches, the data that shares its numbers, the lines
   of the doc of decisions that decide it. When `flow.md` names a recipe (F237: `recipe: web`), read
   `${CLAUDE_SKILL_DIR}/../canon/recipes/web.md` too, and say in **What changes** which of its folders each piece enters.
   When a result matters, measure it with a short script, so the plan carries numbers instead of guesses.
2. **Write the rule first,** in one or two lines, as the author would read it. If that is hard, the
   design is not ready: stop and talk.
3. **Size it.** Estimate the lines with tests. A feature is one idea, whatever its lines. Only when
   `flow.json` sets `size`: above `size.ok`, split it **now** into two ids (`A5a`, `A5b`), each its own
   branch, never after the build.
4. **Present the plan, then stop.** In the author's language, short, one block per feature:
   - **The rule:** its lines for the doc of decisions.
   - **What changes:** one line per place it touches.
   - **Branch:** `feature/<id>-<slug>` from the integration branch (or the base it stacks on), and the
     commits, one to three, each one step that reads alone (under `size.ok` when set).
   - **Tests:** their names, which read like the rule.
   - **Measurement:** what runs over which cases, compared against what, and which result means the rule is
     broken.
   - **To test by hand:** what the author will try, and the question for each.
   - **Risks:** what else moves with the change.
   - **Size:** ~lines; with a `size`, ok | ⚠️ needs a yes.

   With `--subagents` on, the plan of a batch also carries **the split** (below, `--subagents`), before the yes.

   And one **To decide** for the whole batch: numbered, each naming its feature, the recommended
   answer first. Every conflict with the docs or another item goes here.

   Then wait. The answer holds for the whole batch.

**`--dont-ask`:** do Part 1 but do not present it or wait: take every recommended answer and build. The
questions and the answers taken go in the report under **Decided without asking**. It still stops on a
change to a decision of the author with no recommended answer: ask, and go on with the features that do
not depend on it.

**Bare, the batch accumulates.** The author tests releases, not batches. With `ship: direct` the
features stay in `dev`, and the report keeps its **Teste** steps (they are gathered when the release is
composed) but ends with the command of `FLOW --next` (with a pointer, the next of the track; in `manual`, called by `/leap`,
the report carries the plan of that next one), with one line saying how
many features wait in `dev` for the next release. With `ship: pr` the features stop at `built` and the next
command is `/pr`.

**`--release`:** after the batch closes, compose the release from what is in `dev`, as `/release --plan`
does for a harvested one: whole packs (a pack only partly in `dev` is split in the roadmap first, as a
recommended answer under **To decide**), a name for what the author will see, its row in the Releases
table with the version `dev` is at. Then measure its canon: `FLOW --canon "<release name>"` writes one
`kind: canon` line in the ledger and prints what changed since the release before (▲ worse, ▼ better,
by the principle of each measure, and the zone of each): that block is the one the report carries (contract, section 9). The report then carries the **Teste** steps of
every feature in the release, not only this batch's, and ends with `/test-notes <version>`. `/feature --release` with no id
builds nothing: it only composes the release. With `ship: pr`, features still in `built` or `review` stay
out; say so and point to `/pr`. The release closes, as always, with `/release --close` after the notes
(G4).

## Part 2: the build (gate G1)

5. **Start:** `FLOW --save <scratchpad>/flow.json`, before anything moves in the plan (it also keeps the state this batch starts
   from and what Flow recommended, F192), once for each batch, and keep `git rev-parse HEAD` as the batch's base for
   the ledger. Mark the items `doing`. Open `<scratchpad>/batch.md`: the plan as it was approved, the answers, each feature as it
   starts and closes, its numbers, every doubt. If the conversation is summarized midway, the batch
   picks up from it.
6. **Branch:** with an integration branch, `git switch -c feature/<id>-<slug> <base>` per feature, as the
   plan said. With `ship: direct` and no integration branch, work where `flow.md` says.
7. **Implement** as `flow.md` says the project writes behavior. Everywhere:
   - what the author wrote is law; the machine fills only what is blank;
   - seeded and deterministic: the same input and seed give the same output;
   - data, not branches: numbers, vocabulary and content live in data files; no code branches on the id
     of a piece of content;
   - **the tree shows the modules** (F239; contract, section 6): one class per file, named after it, the folders as the
     namespace. What this feature adds is born so; the close of the batch names what was not;
   - **a project with a recipe is built in it** (F237), from the first piece: the folders and the direction are those of
     `flow.md` and `.flow/layers.toml`. An inner layer enters only when the recipe says it pays for itself, and its line enters
     both files in the same commit. No import goes against the order: the test of the layers is in the suite;
   - **the ladder** (F29), for each piece the machine fills, after reading the code it touches: stop at
     the first rung that holds. 1 does it need to exist? 2 is it already in this code? 3 does the
     language's standard library do it? 4 does the platform (the browser, the engine, the system)? 5 an
     installed dependency? 6 one line? 7 only then, the least that works. What the author asked is never
     cut, nor validation, error handling, security or accessibility. A piece that stopped on rungs 1 to 6
     is one line of **The ladder** in the report: the piece and the rung.
8. **Make it reachable.** A rule nothing triggers is never tested: real content or a real path uses it.
9. **Test it** (names that read like the rule), run the suite and the validation of `flow.md`. Red
   outside the feature's scope → stop that feature and report.
10. **Measure it** as `flow.md` says, against the numbers before.
11. **Check the size,** `git diff --shortstat <base>...HEAD`, for the report; over `size.max`, when the
    project sets one → stop and propose the cut.
12. **Keep doubts in the log** instead of stopping: an unforeseen detail takes the smallest path and is
    reported as a deviation; a change to a decision of the author sends that feature back to `todo`
    (its changes kept as a patch in the scratchpad) and the batch goes on without it and what depends
    on it; a bug or an idea outside the batch becomes a suggestion.
13. **Update the docs:** the doc of decisions (how it works now, the author's `[D]`, Claude's `[P]`) and the
    others `flow.md` names.
14. **Commit** in PR-shaped commits, messages starting with the ids. Push only with `--act` (or when
    `flow.md` says pushing is the author's standing word).

### The hostile review (gate G2h, decision 0012)

By **the hostile reviewer** (contract, section 11). On by default, per feature, after its commits and its green suite, before `built` or the merge into `dev`. None
for a feature that changes only text or the plan, or with `hostile` off (`FLOW --config`).

- Follow `${CLAUDE_SKILL_DIR}/../hostile/SKILL.md`, sections 1 to 3, with the feature's id: 3 files at most, one
  angle, one fresh agent. How many of these is the row `attack` of `FLOW --engine`: that many on every feature that changes
  code, each with its own angle, at the same time; its other number is for a diff that touches a file of `core`
  (`flow.json`), where one of the angles is `promise` until it was spent on that file. When it says so under the table, the agents of
  this skill (the hostile ones, the verifier) open with that effort.
- **Old or new.** Run each red test on the commit the feature started from too. Red there → the bug was there
  before: it becomes an item of the plan, never fixed inside this feature. Green or without meaning there → it is of
  this feature.
- **The bugs of this feature,** in every mode: fix each one, one commit per bug with its test, and the whole suite
  after. The fix is not reviewed again.
- **The old bugs and the hypotheses** enter the plan by themselves, as section 4 of `/hostile` says, at the close of
  the batch: never ask the author which ones count (F75). A hypothesis you can settle by writing its red test is a
  bug: treat it as one. The design questions go in the report, beside the **Teste** steps, and wait for nobody.
- Keep the counts for the ledger: `bugs` (of this feature), `old`, `known` (already on the list), `hypotheses`, `questions`, `items` (what the review put in the plan: new ids), `tokens` (what the
  agents spent, when the harness says it).

### `--verify` (gate G2)

On when the row `check` of `FLOW --engine` has somebody. Per feature, **the verifier** (contract, section 11): one fresh agent, read-only in a `git worktree`, given the **plan and the diff**, not the
builder's report: the path of the plan as it was approved and the two commits of the diff, never your account of them. It tries to refute: deviations from the plan or from a decision of the author, tests
that would pass with the feature broken, rules of the contract broken, facts of the plan the code
contradicts. It returns findings `severity · file:line · claim · evidence`. Critical ones go back to the
builder once; what remains goes in the report.

**What a yes approved (F136).** In a project that began by the start of `/flow`, the roadmap keeps, in the row of its
first pack, the three lines the first yes approved (🎯 Got it, 🏄 First, ⏭️ Later). The verifier gets them with
the plan, and its first finding answers one question: is what was built what "First" promised?

### `--subagents`

**The split** (F200) is of the script, never yours: how many agents, what each one takes, and in which step. It is the cut
of `/pack`: what touches the same files or waits for each other goes to one agent, since each agent reads the project
again. One call, with the files you read for the plan (the same JSON of `/pack`: `files`, or `hold`, the question; `opens_agents`):

```bash
FLOW --split <ids, by comma> --flags <the flags typed> <<'END_OF_THE_FILES'
{"F1": {"files": ["src/a.py"]}, "F2": {"files": ["src/b.py"]}}
END_OF_THE_FILES
```

`--subagents` is the cheapest split; `--subagents max`, typed in each call and never kept, the most parallel one: an agent for each feature, all
that nothing forbids at the same time, and the table says what forbids the others. A project whose `flow.md` says one
writer → `"one_writer": true` beside the entries, in both forms: no agent builds, this session does, in series. Paste
what it prints in the plan, as it prints, before the yes; with `--dont-ask`, in the report. The files are a forecast: one
that proves wrong in the build stops the two features it ties until the first is integrated.

Each agent is **the builder** (contract, section 11) of what it takes.
The features of a step are built by agents at the same time, following the recipe of `flow.md` (worktrees, or
the same folder with each agent owning its files); the next step starts when the one before is integrated. "No agent" →
build here, as without the flag.
Each brief is a file, whose path the agent gets, and carries sections 3, 6 and 7 of the contract verbatim, the approved plan of its features, and
only the flags the user typed. An agent owns its code, data and tests, runs its tests and the suite, and
returns the report of the contract. The parent owns the docs, the plan, the version, the build and the
merges: it integrates each report as it comes, runs the full validation once at the end, and writes the
docs. Launch only what the dependencies allow.

### `--delegate`

The whole batch goes to **one fresh agent** (F201), **the builder** (contract, section 11), never a fork: it plans and builds the features in order, taking
**every recommended answer** as with `--dont-ask`, and only its report comes back. The author's conversation stays
short, and free while it works. Typed with `--subagents` in the same call → ask which of the two: one is a single agent in
series, the other several at once. A `--subagents` kept, or turned on by the effort, gives way to a typed `--delegate`. No tool for agents in this
session → say so, and build here with `--dont-ask`. A feature marked 🤖 in `Depends on` opens agents, and a delegated one may open
none: refuse the flag, by its id.

1. **Before:** "Before the plan" and step 5 of this file, here. Then the brief, a file in the scratchpad put together by a
   command (the long parts copied, never typed again) whose path the agent gets. It stands alone: the folder, the branch
   to start from, the ids with their rows of the roadmap and of the checklist, word for word, the answers the author
   already gave on them, the flags typed, sections 3, 6 and 7 of the contract verbatim, and the paths to read first:
   the project's `.claude/flow.md`, and this file, of which it follows Part 1 without the stop, and steps 6 to 12 and 14. It opens
   no agent, writes neither the plan nor the version, merges nothing and publishes nothing. Same model as this session.
2. **While it works,** it is the one writer of the checkout: this session changes no file there (`/note` may, its file is
   out of git) and does not ask it how it goes.
3. **A decision with no safe default** stops that feature: it goes back to its last clean commit, the agent **goes on with
   the features that do not depend on it**, and the question comes in the report (this
   session writes its state, `todo`, in the plan). Red tests outside the batch or a conflict stop it all.
4. **When it returns,** check before believing: its branches and commits, `git status` clean, and the suite run here
   once. **The hostile review is of other agents,** as above, called by this session: the builder never
   attacks its own code. A bug it confirms goes back to the builder, which still has the code in mind: one commit per bug
   with its test. No longer there → fix it here.
5. **Part 3 is of this session:** the plan's states, the docs `flow.md` names, the version, the merge, the ledger with `--flags delegate` when an agent built it (so
   that what it cost can be told from the others) and the report, short, with **Decided without asking** from what the
   agent answered by itself, and the questions that came back.

## Part 3: close

15. **The state:**
    - `ship: pr` → each feature `built`, with its branch and sha in the proof. The version and the build
        happen when `/pr` merges it.
    - `ship: direct` → merge or commit into the integration branch, each feature `dev` (or `done` in a
        project with no integration branch); move the version (contract, section 5) in every version
        file of `flow.md`; build with the project's build command and test the build.
16. **The ledger:** `FLOW --ledger <base> --ids <ids> --model <model of this session> --tests <p/f/s> --since <scratchpad>/flow.json`
    (the file of step 5: the line keeps the state before, what was recommended and the state after; a line is never edited later),
    with `--hostile bugs=<n>,old=<n>,known=<n>,hypotheses=<n>,questions=<n>,items=<n>,tokens=<n>` when the batch was
    reviewed (the sum of its features), and the `--effort`, the `--high` and the `--flags` the author typed for this batch (`--flags subagents,max` for the most parallel split).
    Under its JSON line it prints **the block of the turn** (F142): the report opens with it, as it prints, with the ⚪ and 🗂️ lines that come
    after it, when there are any (F239).
17. **The report,** for someone about to try it, in the author's language, 40 lines at most, in the
    template of `flow.md`. With no template:

```
<the block of the turn, as `--ledger` printed it>

One line: what this batch brings.

## What changed
- one fact per bullet, up to 6
- **Not yet:** what is missing, with the id that will do it
<with `.claude/flow-cases.json`, the two lines of `FLOW --roll` (contract, the die)>
**Test:** 2 or 3 numbered steps, "do X; Y should happen"

## For who changes it
- `<file>`, `field`: what it does, the value, a value to try and what it causes

<with --release, the canon block, as `--canon` printed it>

<called by /pack: the table of the release, as `FLOW --pack` printed it, and no next command>
<next command: /pr with ship pr; /feature with ship direct; /test-notes <version> with --release>
```

After it: `FLOW --since <scratchpad>/flow.json`; **Deviations**; **The ladder**, when a rung held; with `--dont-ask`, **Decided without
asking**; with `--verify`, what the verifier left;
**Hostile review**, one line (the files, the angles, the counts, what was fixed), then the items it put in the
plan, with their ids, and its design questions, one line each; **Suggestions** `S1, S2`, each with the feature it
came from; the questions still open, recommended answer first. Nothing in the report is a guess: each
value to try and each test was run before it was written. What only a human can judge is marked "by hand
only" or "by ear only". With `explain: result`, the contract (section 9) says what leaves this template.

## Scope

Only the features named, as the author's answer left them. The smallest rule that makes the idea visible
is better than the complete one. A suggestion waits for the author, however small it looks. Green tests
do not close a feature: the author tries it.
