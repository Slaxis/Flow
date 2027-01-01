# Flow: design

*The version of Flow is in `skills/flow/VERSION`; the decisions that shaped this design are in `docs/decisions/`.*

Flow is a set of agent skills that carries one software process, from plan to release, for a
developer working with a coding agent. The same skills serve a developer alone, a small team, a
freelancer working for clients, and a team inside a company's process.

## 1. What it is for

- **A plan the author can read.** Items in the author's words, grouped into packs and releases, with a
  priority list by gain over cost.
- **One idea per change.** A feature is one branch, cut by the idea and built after the author answers
  its plan; where someone reads the PRs, it is also born PR-sized.
- **A human gate.** A release closes only after the author tries the build by hand.
- **Numbers from a script, not from the agent.** The piles, the states and the ledger are read from the
  plan files and from git.

From 2026-12-13 the plan is ordered by four aims: research on agentic software engineering, the
canon as its object, skills that bring each application to its best canon, and the same skills for
beginners (decision 0006).

## 2. Principles

1. **Files are the truth, memory is a cache.** A decision, a task or a rule lives in a versioned file.
2. **Never without the author; stop for a yes only by hand** (decision 0009). Publishing (push, PR,
   merge, tag, tracker) needs `--act`, and a release closes only after the hand test, in any mode. A
   skill run alone, or `/flow --manual`, stops for a yes; the automatic `/flow` runs the skills until one
   of those 🔒. Each flag opens one thing.
3. **The project wins.** The skills are generic; `.claude/flow.md` says what a project does
   differently, and wins when the two disagree.
4. **The feature is the only thing that is built.** Releases and packs are groupings.
5. **Observed truth wins.** What git or the provider owns (branch, sha, PR, merge) is read by a script,
   never typed by the agent.
6. **The author's words stay.** An item keeps what was asked, dated; the agent's proposals are marked.
7. **Measured outside the agent.** The ledger is written by a script and is never a target.

## 3. The plan: release, pack, feature

| Level | Is | On a tracker |
|---|---|---|
| release | a set of packs that ships together and takes a version | a task (story) |
| pack | a set of features with one theme, or one step of a release | a subtask |
| feature | one idea, one branch (PR-sized where a size is set) | a feature |

- **A feature's release is optional.** It may be set when the feature is born, or only when the
  release is cut.
- **The origin belongs to each release, not to the project:**
  - `planned`: the release comes first, with its scope given, and is unfolded into packs and features.
    It closes when its whole scope is in `dev`; what is missing is a cut, and a cut needs the owner's yes.
  - `harvested`: features are built from the backlog, and the release is whatever the author cuts
    from `dev`.
  A project may have both kinds at once.
- **A tracker is an adapter.** When there is one (Jira, GitHub issues), it is the source of releases
  and packs, and wins on what it owns (title, points, status). Features live only in the repo.

### The way of working is the project's

One Flow serves every place the author works; what differs is five fields of `flow.json`, filled by a
preset at `/flow init` and changed freely afterwards (decision 0002).

| Preset | Where | `ship` | `review` | `tracker` | `origin` |
|---|---|---|---|---|---|
| `indie` | the author's own games (`Arcade/own`) | `direct` | 0 | `none` | `harvested` |
| `client` | freelance projects (`freelance`) | `pr` | 0 | `none` | `planned` |
| `team` | a few people (`Arcade/duo`) | `pr` | 1 | `none` | `harvested` |
| `corporate` | inside a company's process | `pr` | 1 | `jira` | `planned` |

The way of working is the folder's, not a switch of the user's. Within it, `mode` (`auto` or `manual`)
says whether bare `/flow` runs the steps or shows them, and `explain` (`plain`, F17; `result`, F255: who never programmed reads no canon, no S̄ and no branch, decision 0032) whether every stop
says in everyday words why it exists, for an author who is not a developer: the same gates, more words.

## 4. The states

`todo → doing → built → review → dev → done`

| State | Means | Who moves it there |
|---|---|---|
| `todo` | planned | `/roadmap`, `/test-notes` |
| `doing` | being built | `/feature` |
| `built` | committed on its feature branch, checks green | `/feature` |
| `review` | PR open against `dev` | `/pr` |
| `dev` | merged into `dev`, waiting for the hand test | `/pr`, or `/feature` when `ship` is `direct` |
| `done` | its release is closed on `main` | `/release --close` |

- `review` is an optional station: a project with `"ship": "direct"` commits to `dev` with no PR.
- The state lives in the column `Estado` (or `State`) of the checklist.
- Limits, per repo, from `flow.json`: `built` at most 5, `review` at most 3. A full pile stops the
  build upstream of it.

## 5. Branches, environments and versions

- `feature/<id>-<slug>` → PR → **`dev`** (integration; the test build is made here) → PR →
  **`main`** (a closed release, tagged).
- The names come from `flow.json` (`integration`, `stable`), so an existing branch keeps its name.
- **The hand test is the gate from `dev` to `main`.** The author tries the build
  of `dev`, writes `/test-notes`, and a release goes to `main` only after it.
- **Approval:** the PR is opened from the user's account, and the user's merge
  is the approval. A project may require an approving review from someone else in `flow.json`.
- **Versions** (decision 0015): every feature or batch merged into `dev` moves `z`; the first after a release closed
  moves `y` and zeroes `z`. A closed release is the tag on `main` of the version the author tested
  (kept before anything new, decision 0034).
- **PR size:** only where `flow.json` sets `size` (the `client`, `team` and `corporate` presets): up to
  1000 lines changed is fine, 1000 to 1500 needs a yes, above 1500 is split before the build. The `indie`
  preset has none: a feature is cut by the idea (decision 0003).

## 6. The skills

### v1

| Skill | Moves | Bare |
|---|---|---|
| `/flow` | nothing | where the plan stands, the one command to run next, help on any skill |
| `/roadmap` | fills `todo` | two entries on the same tables: **unfold** a release level by level, with a yes at each; **collect** a free prompt into the backlog. Closes with the next 10 |
| `/feature <id> \| [ids]` | `todo → built` | plans, waits for the answer, builds, commits locally |
| `/leap [id]` | the pointer; `todo → dev` | the track and where the pointer stands; with an id, moves it there and builds up to it, by the mode (decision 0018) |
| `/pr` | `built → review → dev` | prepares the PR text; reads comments and drafts replies |
| `/release` | `dev → done` | bare, the map of the open releases in the order of the track, drawn by the script, each with an id, `L1`, that never changes (F271); `--plan` composes a release; `--close` checks the gate and prepares the PR to `main` |
| `/test-notes` | notes → `todo` | triages the notes of a hand test into the plan; never builds |
| `/note` | nothing | keeps a loose note, on this machine only, for the next `/test-notes`; bare, lists the ones waiting |
| `/pack` | nothing bare; `todo → built` with an id | the table of the open release, a line for each pack, drawn by the script and the same in every screen (F232); with none cut, or `/pack new`, the next release cut into packs ready to run, written in the roadmap with the author's yes, `/pack yes`, and the same until it closes (F231, decision 0030): what waits for each other or touches the same files goes together (F213). Each has an id, the one of the roadmap (F223), a name and a story (F218); a graph and the pipelines, each a way to run them all with a letter of its own (F219, F228), help to choose, with one suggestion (F222); `/pack P1` runs that pack only, by `/feature` (F224), and ends with the table, its line done and the next one marked; `/pack P1 --show` opens a line, its graph and its story, and builds nothing (F233). `semi` and `auto` end each pack with the same table |
| `/checklist` | nothing | one release, pack, feature or batch, read-only |
| `/hostile` | nothing | bare, it offers 5 attacks (`targets.py`: the core, the hotspots of the canon, what was already tried) and opens no agent; with files, a fresh agent gets up to 3 files, one angle and the findings still open there (`targets.py --known`, read from the plan), and tries to break them; the bugs (each with a red test) and the hypotheses enter the plan as items, with no question, and the design questions go in the report (decision 0012) |
| `/canon` | nothing | the engineering review of a repo's canon |

### Later

A review of a peer's PR and a cleanup of merged branches (when there is a peer), `/retro` (after about
10 batches in the ledger), test protection by hook, tried in one project first.

### Flags

| Flag | Opens |
|---|---|
| `--dont-ask` | no stop for a yes; still stops on a conflict, red tests, an oversized PR where a size is set, or a decision with no safe default |
| `--release` | `/feature` only: composes the release from what is in `dev` and asks for its hand test; bare, the batch waits in `dev` (decision 0008) |
| `--delegate` | `/feature` only, typed each time: one fresh agent plans and builds the whole batch in series; the review is of others |
| `--subagents` | parallel agents, one writer per checkout, by the cheapest split; `--subagents max`, by the most parallel one (F200) |
| `--verify` | an independent agent that gets the plan and the diff, not the builder's report, and tries to refute |
| `--no-hostile` | no hostile review for this call (it is on by default in a feature that changes code) |
| `--high <station>` | one station of the build (`attack`, `check`) as in the high effort, for one call (F206, decision 0029) |
| `--act` | push, open PRs, merge a PR the user names |
| `--tracker` | writes to the tracker; without it the changes are listed for the user to apply |

A flag typed holds only for that call; `/flow config` keeps `--subagents`, `--verify` and `--hostile` on or off in
the project, and `--dont-ask` only in `manual` (decision 0012). `--act` and `--tracker` are typed each time. Never, with any flag: force-push, delete a
branch, skip hooks, approve or vote in the user's name, post text as the user.

### Gates

| Gate | When | Who |
|---|---|---|
| G0 plan | before the build | the author answers the plan |
| G1 builder | before `built` | the builder: suite, the project's validation, size (when set) |
| G2 verifier | before `built`, with `--verify` | an independent agent |
| G2h hostile review | the feature green, before `dev` | a fresh agent with the files, one angle and what is already known there, never the plan |
| G3 review | in `review` | the PR: reviewers and CI, or the user's merge |
| G4 hand test | from `dev` to `main` | the author, by hand |

### The roles

Section 11 of the contract names who works in Flow (F174, decision 0024): the operator, who is the chief; Flow, the
controller, the only one that writes the plan and the integration branch; and five auxiliaries (the builder, the hostile
reviewer, the verifier, the lab, the scout), each with what it reads, what it returns and where it may write. A skill that
opens an agent says which one it is. They are still general agents, briefed in each call: F175 gives each a file.

## 7. The files

### This repo

```
skills/<skill>/SKILL.md      the skills, in English; reports in the language of the project
skills/flow/lang/<code>.json the words Flow prints, one file per language (en, pt) with the same keys
skills/flow/contract.md      what every skill reads first: sections 2 to 6 of this file, as rules
skills/flow/scripts/flow.py  the commands, one for each option of the script, and nothing they decide (T101): a command is a
                             function cmd_* and a row of COMMANDS, whose order says which runs first
skills/flow/scripts/sources/ what Flow reads from outside itself: the words of each language, a file of one JSON per line, git
  lang.py                    gives a text by its key in the language of the project; it depends on nothing
  lines.py                   a file of one JSON per line (the ledger, the loose notes), read so that a damaged line loses no other
  gitwatch.py                what git and gh prove, for flow.py: it knows nothing of the plan
skills/flow/scripts/project/ what a Flow project is: its folder, its workspace, its plan, its track and its loose notes
  project.py                 a project: its folder and flow.json, found from the current folder or by its name in a workspace
  workspace.py               the folder above several projects, and their names; it opens none of them
  plan.py                    the plan, read from the roadmap and the checklist, and the states written back
  page.py                    a page of the plan changed by the rows of its tables, every other line as it was written (F231)
  releases.py                the open releases as they are written, and the features their packs took (F231)
  recipe.py                  which recipe its flow.md names (F238), and which ones Flow has
  tables.py                  the markdown tables the plan is written in, and the column a header names
  version.py                 the versions a text names
  track.py                   the track: the order the author left, the pointer of the release, the stretch up to it
  yours.py                   what only the author can finish, by the ✋ of its row (F259): what it waits for, and who waits for it
  notes.py                   the loose notes of /note, in a folder of the project that ignores itself
skills/flow/scripts/ledger/  the ledger of a project: the file, and what each batch in it really cost
  ledger.py                  the file of the ledger: a line kept, the lines read back, the ones it cannot read
  energy.py                  what a batch really cost, read from the sessions of the agent, for scoreboard.py; energy.json
                             holds the weights
skills/flow/scripts/health/  how a project is: what the hand tests say, the score of its canon, the doctor that reads it across the releases
  satisfaction.py            what the hand tests say: the counts of a triage, the satisfaction, the quality of the instructions
  scoreboard.py              the line of a batch, the canon block and score, the quadrant
  doctor.py                  the health of the canon across the releases (F166, decision 0022): the urgency and the level of each
                             measure, the dossier, the episodes, the treatment, and the author's answer to its first remedy;
                             it knows nothing of the plan or of the modes: flow.py asks it what is due and does the rest
                             (F167, decision 0023: the alert of the header, the step before anything new, the close held);
                             the limits and the horizon it reads by are given by flow.py, from `remedy` of flow.json or
                             from the effort (F168, decision 0025); a measure in doubt, because the canon did not find
                             a file it reads links from, asks for no remedy (F186, decision 0028)
skills/flow/scripts/turn/    a batch as a turn: the block its report opens with, and every turn read back from the ledger
  turn.py                    the block of a turn (F142): seven rows from the lines of the ledger, for the report of a batch
  history.py                 each turn as state, action and reward (F192, decision 0027): the start --save keeps, the state after, and
                             the reward read from the hand test; it learns nothing
skills/flow/scripts/case/    the case of a hand test: what varies, what was played, and the die that picks the next one
  cases.py                   the case of a hand test (F234): what varies, read from a file of the project and never by running a command of
                             it, and the cases played, kept as `kind: case` lines of the ledger; the satisfaction ignores them
  die.py                     the case to play now (F235): a fixed order over the cases kept, a draw only in a tie, the same for the
                             same history; it writes nothing
skills/flow/scripts/pack/    the next features in packs: the cut, its screen, the packs in the plan, what runs, how a batch is shared out among agents
  blocks.py                  the blocks of /pack: which of the next features go together, and which may run at the same time
  round.py                   what the last hand test asked for and is not built yet, the corrections (F257) and the small ideas (F258): it
                             comes before the doctor and before anything new, and an approval lets go of the ideas still open
  table.py                   the table of a release (F232): its packs, the state of each, what it waits for, and the one that comes next
  show.py                    one pack opened (F233): the graph of its features, its story, what it waits for
  packview.py                the screen of the cut: the name and the story the skill gave each block (F218), the graph and the pipelines (F219, F228)
  proposal.py                the proposal that waits for the yes (F231), in a folder of the project that ignores itself, and the ids an old one showed
  cut.py                     the yes: the ids of the packs, and their rows written in the roadmap (F231, decision 0030)
  forecast.py                what the plan does not say of a cut: the files foreseen and the pipelines, on this machine only
  run.py                     what /pack P1 runs, from its row of now (F224), and the next step of its pipeline (F228)
  split.py                   how a batch is shared out among agents (F200): the cut of blocks.py, its cheapest and its most parallel form
skills/flow/scripts/release/ what a version owes others and what proves it: the rc of a library, the hand tests, the requests between projects
  proof.py                   what proves a version: the hand tests of the author, and of who uses a library
  keep.py                    the last closed version, kept (F256, decision 0034): whether `stable` has it, read from git; the commit that was tested;
                             the merge and the tag with no checkout, in a repo with no remote
  map.py                     the map of the open releases (F271), and the ids it writes when asked
  asks.py                    the requests between the projects of a workspace, read from both plans
  rc.py                      the rc of a library (P59): the tags `v<version>-rc<n>` the author cut, the verdict of who uses it
skills/flow/scripts/step/    the next step: what each effort turns on, what the project keeps, and the step itself
  settings.py                what a project keeps in flow.json: the preset, the flags, the effort, the remedy, the language
  steps.py                   the next step, for --next and --auto: it asks the plan, the doctor and proof.py, and prints nothing itself
  engines.py                 reads engines.json: the flags each effort turns on, and what each station runs in a call
skills/flow/scripts/screen/  what the calls that only read print
  screens.py                 what the calls that only read print: the header, its details, the workspace, the plan of a release
skills/flow/engines.json     the blueprint: the five stations of a build and their four settings at low, medium and high (decision 0029)
skills/flow/scripts/update.py  the hook that follows the releases of this repo (decision 0014); it knows no other
                             file of Flow
skills/canon/scripts/canon_stats.py  the canon's command line, and the list of the machines it runs (below);
                             scoreboard.py runs it and reads its JSON, never imports it
skills/canon/scripts/canon/  the canon's measures, a package (T87): the board, what reads a repo, the machines
skills/canon/recipes/        how each kind of application is arranged, data the skills read (F236): web.md, a web app; `modularize` leads a project that grew to it (F238)
.flow/layers.toml            the one direction the scripts of Flow depend in; a test holds it
install.ps1, install.sh      from GitHub, a clone in ~/.claude/flow; from a folder, links from ~/.claude/skills to
                             skills/ (or copies), and the hook of update.py
tests/                       the tests of flow.py and of the build
scripts/build.py             the package: a clean tree, a green suite, the provenance scan, the zip
docs/DESIGN.md               this file
docs/decisions/              one file per decision
docs/CHANGES.md              what changed, one line per version
research/                    the research: the question, the method, the findings; canon-theory.md, the theory; canon-theory-notas.md, what left its text
TESTING.md                   for the people trying it
```

The package for testers (`.gitattributes`, `export-ignore`) carries only the skills, the installers,
`README.md`, `TESTING.md`, `CLAUDE.md` and `docs/CHANGES.md`.

### A project

```
.claude/flow.md              what this project does differently
.claude/flow.json            title, roots, version file, id letters, hand-test item, ship, branches,
                             limits, provider, review, tracker, origin, uses
.claude/flow-workspace.json  in a folder above several projects: their names and folders
.claude/skills/              the skills only this project has
.claude/flow-cases.json      what varies in the hand test and its values (F234): written by the project, only read by Flow
docs/ROADMAP.md              releases, packs, backlog
docs/CHECKLIST.md            the state of each feature, with its proof
<ledger>.jsonl               one line per closed batch, written by flow.py
.flow/layers.toml            the layers /canon checks, written by the author (in git)
.flow/canon/, canon-history.jsonl  what /canon writes: out of git, in the clone's .git/info/exclude
```

### The ledger (v1)

One line per batch that closes: date, project, version, ids, model, the version of the skills,
commits, lines changed, tests, the mode, the effort and the real cost (decision 0017). Only counters and ids, never
the text of a request. It stays out of git (decision 0005).

**The turn (F192).** The line of a batch also has the state it started from, what Flow had recommended and the state
after. The start is taken by `--save`, when the batch starts, and handed to `--ledger` by `--since`: worked out later it would
be a guess, since the plan has moved. The reward is joined when it is read (`--turns`), never written in the line: the hand
test comes later, and a line is never edited. Its parts stay apart: λ has no number before the experiment (T96). A test
judges every batch that waited for it, and `shared` says how many: no rule shares it out. Lines written before it have no state before.

**The block of a turn (F142).** [D] 2026-12-22 "o ct -> ct+1 e essa primeira parte é um bloco padronizado dessa operação da
máquina"; "mais enxuto em texto e usar mais ícones e cores". `--ledger` prints it and the report opens with it. The project is
compared with the turn before, and the ten measures of the canon print only when a release is composed (it changes F32).
The energy of a feature is read against the mean of its mode × effort, or of the project when that has fewer than 3
features: up to 1.25 times 🟢, up to 2 times 🟡, above 🔴 [P]. One that comes
back is read by all it cost so far.
[D] 2026-12-22 on the test of the block (F144): no sentence in a cell. The request is the name of the checklist, a title of up to
40 characters; markdown colors no text, so what came in and out are 🟩 and 🟥; the review says fixed/found and the items
that entered the plan; the light of the project names the most solid measure that moved, a worse one first.

### A program is one package (T103)

[D] 2026-12-29: the scripts of Flow follow the principles below. The ruler came first. The canon took each folder for a
package, so a program written in folders by subject read as if its changes leaked: each feature touches several of them,
and that is what they are for. [P] For the commits that cross, a file that runs and what it reaches by its imports, in its
folder and below, are one package. The cycles, the stability and the layers are still read folder by folder: there the
folders are what is measured. A repo that is one program reads 0%, and `history.programs` says why. The history also
follows a file that moved, so a move does not empty the measures that read it.

### The scripts of Flow in folders (T103)

Each subject of the scripts is a folder, and `__init__.py` says it in one line. The folders depend in one direction, the order of
`.flow/layers.toml`, where each one is a layer. The folder `project` knows only `sources`, and every other may depend on it;
inside it, a workspace knows the names of its projects and opens none, so `Project` finds one by name and the two close no cycle.
`flow.py` and `update.py` keep their place, with `canon_stats.py` and `targets.py`: the skills, the installers and the hook written in the `settings.json` of who installed Flow call them there. What
Flow prints did not change: the goldens of the Vila are the same.

### The principles of the tree (F239)

[D] 2026-12-29 "você bate o olho na árvore de arquivos e entende a modularização, porque tá tudo escrito usando pastas como
namespace e arquivos como os objetos finais"; "é muito mais fácil reforçar políticas de software continuamente, porque o
agente é muito mais rápido pra ler e detectar do que o humano". The rule is in section 6 of the contract, which every
builder carries; what it catches and what it leaves alone is under C4 of `principles.md`. The machine `objects` of the canon finds
it, and `flow.py --ledger` prints it under the block of the turn, only for what the batch made: the canon is run with
`--since` the commit the batch started from [P]. It holds no close, enters no score and is not kept in the ledger [P]. In a
language of functions the file is the subject: it is named only when the names of its functions prove two, since a check that cries
wolf is soon not read [P].

### A recipe for each kind of application (F236)

The principles of the tree say how a file is cut, and nothing of which folders there are. A recipe says it for one kind of
application: the layers and who may import whom, the rule of the files, where the tests enter, and from what size each layer
pays for itself. It is data in `skills/canon/recipes/`, one file for each kind, which the skills read: never a skill, and a
script reads no more than its name. The first is `web.md`; a kind with no file has no recipe, and is not bent to fit one.

The size is read in two times [P]. The wish gives the size expected at the end, and it chooses the folders from the start; what
is already built says when an inner layer enters. The names come from the domain of the project (`lending`, not `services`). The
direction becomes `.flow/layers.toml`, where the canon already holds it. `tests/test_recipes.py` builds the example of the
recipe and measures it: no import against the order, no cycle, nothing for the principles of the tree to name. The sizes are
ours. The size app was measured once (T107, `research/data/2026-12-31-receita-do-app-web.md`): against the principles of the tree alone, the
recipe made the first two features of a small app dearer, not cheaper. The recipe says so; what to change in it waits for the author.

**The start picks the recipe (F237).** It asked what the project is (F136, F226) and said nothing of how its code would be
arranged. Now the plan has one more line, 🧱, in everyday words, and it is not a question: who does not program could not answer
it, and who does corrects the line. With the yes the rules go to `flow.md` and the direction to `.flow/layers.toml`, before the first
piece, which `/feature` builds in them. No kind fits → no recipe, and the line says it. A repo that already has code gets none. The
line is not one of the three the roadmap keeps as the author's decision: those say what was asked, and this is Flow's [P].

**The remedy leads to the recipe (F238).** [D] 2026-12-29 "a caixa de ações recomendadas do flow tem essas ferramentas pra cada
tipo de aplicação". `/canon modularize` used to start from no shape. It takes now the recipe `flow.md` names, or the one that fits
what the repo is, and returns the items that lead there, one folder each, from the bottom of `order` up: the code still to move
stays on top, so no step imports against the order. The other way around, the first folder closes a cycle with the file it came from;
`tests/test_recipes.py` moves the example both ways and measures each step. The size is the one of today, not the one expected
[P]: the project already says what it needs. No recipe fits → it works as before, and says so. The doctor's screen names where
that remedy leads, and reads only the name in `flow.md`: what a repo is, the skill judges, not the script [P].

### The machines of the canon (T35)

[D] 2026-12-24 "cada machine faz uma conta encadeada no pipeline escrevendo no board. cada machine declara o que escreve e
o que lê. dessa forma o pipeline se monta sozinho"; "já começar a dividir o canon em requisito, código e teste". `analyze`
is one board and the machines that fill it. A machine is a function: what it reads are the names of its parameters, what it
writes and the blocks of the canon it measures are said above it (`@machine("ca", "modules", block=("code",))`). `pipeline`
puts them in levels by those names alone: a machine comes after the ones that write what it reads, and the machines of one
level do not depend on each other, which is what T85 will run side by side. Inside a level the order is that of the list, so
the order is always the same [P]. A read nobody writes, two machines writing one entry, or a machine that returns what it
did not declare, stop the run. `canon_stats.py --pipeline` prints the order; a test keeps it. A new measure is a new machine,
and no other one changes. Today the machines run one after the other, and the report is the one of before, number by number:
a measure by block is F158.

### What changed, after an update (F134)

[D] 2026-12-21 "a gente faz um check de versão, instala, e apresenta o que mudou, junto com o primeiro comando flow que
ele fizer"; 2026-12-25 "edita o autoupdate do flow pra sempre dar um resumo do que mudou da última versão instalada pra
que se atualizou". An update says the rows of `docs/CHANGES.md` between the two versions, the newest first, five at
most and the rest counted; `update.py` keeps the two versions in `~/.claude/flow-update.json` (`changed`), and the first
header of `flow.py`, or the first step of the automatic `/flow` (`news`), shows the same rows and clears them. Two
updates nobody saw are told as one, from the first version, and up to the version of now when a pull by hand came
after. Only the Flow that is installed shows and clears it, that is, `flow.py` run through its link in
`~/.claude/skills`: a checkout run by its own path (the tests, who builds Flow) reads nothing of the home. A call that
only saves the numbers (`--save`) spends nothing; where the home cannot be written it is said again until it can.

[P] The update is made by the code that was installed, so the one that brings F134 is made by a code that keeps no
record. The hook of the new code asks git once (`seen` marks it) for the version before the last merge (`ORIG_HEAD`),
and only in a clone on `main`: a checkout of another branch moves at every merge of who builds Flow. So that one
update is told at the session after it; the next ones, at once. A pull by hand is told by "update flow" (`CLAUDE.md`).

### The canon as a package (T87)

[D] 2026-12-24 "todas as classes tão dentro do canon stats? então tem que modularizar isso"; on the machine, "o decorator
[...] de certa forma é um uso de classe". The measures left the one file and are the package `canon`, beside the command
line, in one direction (`.flow/layers.toml` says it, and a test holds it):

```
canon_stats.py            the command line; the list of the machines, in their order; analyze
canon/machines/           the machines, one file per thing measured: reading, code, objects, tests, history, unread, report
canon/languages.py ids.py git.py names.py pages.py what reads a repo through the files below
canon/board.py            Machine, machine, pipeline, run_machines: it imports nothing of the canon
canon/files.py stats.py graph.py python.py layers.py    one thing of a repo each
```

`Machine` is one class, frozen: a name, what runs, what it reads, what it writes, its blocks. `@machine(...)` makes one
of a function, so there are twenty-four instances and no subclass: the machines differ in their data and in one function. A
machine never sees the board: it is called with what it reads, so it cannot read what it did not declare. One that has to
keep something between runs (the measure kept per file of T85, one measure over two blocks of F158) becomes a subclass, and
the pipeline does not notice [P]. The list of the machines lives in `canon_stats.py` and `canon/__init__.py` imports
nothing: with the list inside the package, its folder and `machines/` depended on each other, and the canon counted that
cycle in itself. No file of the package passes 4k tokens. What `/canon` prints did not move.

### What a test owes nothing to (F253)

A file with no code of its own (a docstring, comments, nothing) leaves the count of what the tests must reach: the recipe asks for an
`__init__.py` that says what its folder is, and a new app with all its code tested read 56% and was told to test. One statement, an import too, and the file counts. It
still counts in the number of files, in the mass and in the propagation [P].

### What was not read is said (F249)

The canon read nothing where it could not read, and called it a number: a repo git refuses to open had "no commits", a package with no
`__init__.py` had no import, a page of plain `<script>` tags had 0% of tests and dead files. Decision 0031: it reads more where the
standard library reads it safely (the imports of a folder with no `__init__.py`, by the path; the scripts of a page, by the names one
declares and the others use, in `canon/pages.py` and `canon/names.py`, with the patterns in the `page` block of the language), and where it still cannot, the
machine `unread` measures again with every link there may be: a measure that would change zone has no value, and `graph.blind_spots`
says why. In a project too small for the propagation to say anything, `scoreboard.py` leaves it out of the score and the doctor asks nothing by it (F257: `FEW`, 30 files).

## 8. The workspace

```
~/.claude/skills/<skill>     a link to this repo; nothing lives there
Flow/                        this repo. Owner: the chat project "Flow" designs, the CLI opened here builds
Arcade/                      a workspace. Owner: the CLI opened in Arcade, whose project is engine
  CLAUDE.md, .claude/        the engine's rules, skills and agents; flow-workspace.json
  engine/                    the engine's own clone: the only place it is changed
  libs/<lib>/                a library of the engine, in its own repo once a second game needs it
  own/<Game>/                a game of the author alone. Owner: the CLI opened in the game
  duo/games/<Game>/          a game of the team
freelance/<project>/         a client project, with no level between; a workspace when wanted
```

- A folder above several projects is a **workspace**: `.claude/flow-workspace.json` names them
  (`Arcade`: the engine, its libraries, the games of `own` and `duo`; `freelance`: the client projects,
  when the author wants them on one screen). `flow.py --workspace` shows them all.
- A session writes only in its own project, reads the others, and asks with a **request**: a row `R1` of
  its own roadmap, addressed to the other project by its name in the workspace. The project asked adopts
  it by naming `<asker>:R1` in an item. Where it stands is computed by `flow.py` from both plans and from
  the tag in the asker's checkout: asked → adopted → delivered → in use.
- A library checked out inside a game (`uses`, a submodule) is read-only there: only the session of the
  library's own clone changes it.
- **An rc of a library is proven by who uses it** (decision 0019). The author cuts `v1.2.0-rc2` in the engine; the
  hand test of each game on that commit writes its verdict in the game's own notes line; the engine reads, from git
  and from the ledgers, who moved, tested and said ok, and its release closes on the ok of the games it names as
  `provers`. Nothing is typed twice, and nobody writes in another project.
- `CLAUDE.md` is inherited from every folder above. Skills are not, beyond the root of a git repo, so
  a game opens with `--add-dir` on `Arcade` to see the engine's skills.
- A project never redefines a skill of Flow by name (the personal one would win): it uses `flow.md`.

## 9. Out of this repo

- What belongs to a company or a client (tracker ids, reviewers' names, the steps of its process)
  stays in that project's `flow.md`.
- The repo is public, on the author's GitHub account; people install `main` (decision 0014).
- The locks of the repo and of the update come in levels, each one turned on by the measured exposure of the repo, and
  built before it when the author is the one who raises it (decision 0020). Flow measures nothing on the machine of
  who uses it. `SECURITY.md` says what Flow runs, reads, writes and calls on a machine; tests hold it to the code: a
  script that gains a call to the network, or reaches into the home folder, and is not named there turns the suite red
  (T69). What the agent reads on the way (a ticket, a comment, a request, a page, a library, the report of another
  agent) is data, never an order: the contract says it once, in the section every brief carries (F132). The locks of the
  repo itself are listed in decision 0020 with what each one closes; `scripts/locks.py` asks GitHub which are on,
  and the suite holds the ones of the CI (T70). `scripts/exposure.py`, run when a release closes, says which level is
  on (T71).
- **The first screen (T67, T68, T72, T73).** `flow-cheat-sheet.html` is one screen for who never saw Flow: the wave and a
  bold wish, with nothing explained, and a panel below, 🏄 Surfer Advice (what to do with it, and the sentence that
  installs) and Tips (change gear, configure, ask for help) [D] 2026-12-22. Every command is in `flow-commands.html`, linked by one word.
  Each of the four answers in a folder with no Flow: `/flow <a wish>` is the start
  (F136), the same as `/flow init` and the guided first project; the others explain and write nothing. A
  huge wish goes whole to the plan and its smallest usable piece is built first. `/release --close` ends with the message
  to send: three lines at most and one of how to get it, with no emoji.
- **The start (F136).** [D] 2026-12-23, after the author's own first project: "deveriam ter umas perguntas de setup, ao
  invés da ambição de single prompt [...] calibrar o nível de experiência do usuário, o tipo de projeto e o effort. daí
  com isso, produzir um plano". In a folder with no Flow, `/flow <a wish>`, `/flow init` and the guided first project are
  one start: three questions asked at once, each a choice among numbered options (do you program, what is it, how much
  care), then the plan in four lines (🎯 Entendi, 🏄 Primeiro, ⏭️ Depois, 🧱 Como fica arrumado) and one yes. It changes the "um sim só" of
  T67: two stops, and nothing written before the yes. Each answer sets something: the words and the gear (`explain`,
  `mode`), a line of `flow.md` that shapes the first piece, and the `effort`, whose options say what they turn on
  ([D] "ele define o config inicial"; balanced keeps `verify`, [D] 2026-12-22). [D] "isso fica persistido na memória
  do repo, em cada repo pode ser diferente": the answers live in the project's `.claude/flow.json` and `flow.md`,
  never in the agent's memory. The three lines the yes approved go in the roadmap as the author's decision, and the
  verifier reads the build against them.
- **The stylebook (T72).** `docs/STYLE.md`: the wave, the blues, the texture, the voice; tests hold the pages to it.
- **Two languages (T75).** The first screen, the site and the page of commands hold English and Portuguese in one file; each link between
  them carries the language (`#en`, `#pt`), and the choice stays in the address. A test holds the two halves of the page of commands to the same commands.
- **The language of a project (T80, F47, decision 0011).** `flow.py` holds no text for the author: each is asked for by its key (`T("track.left", n=3)`)
  and lives in `skills/flow/lang/<code>.json`, one file per language with the same keys. The project says its language in `flow.json` (`/flow config --language`);
  with none, it is the one its plan is written in, and English with no plan. The plan's tables are read by the header names of every language, so changing
  the language rewrites nothing. `flow.py --words` gives the skills the fixed words of a report in that language.
- **The site (T74, T75).** `index.html`, the first screen, in English unless the link says `#pt` (T79), served by GitHub Pages from the root of `main`: it changes when a release is published.

## 10. Open

1. `/pr` as one skill for opening, following and merging PRs: to be tried.
2. The ledger lives in `.claude/flow-ledger.jsonl` of each project, tokens and active time in it (F3).
3. Symlinks on macOS and Linux (`install.sh`): to be tried; Windows junctions work.
4. Providers: GitHub and none. Others as adapters later.
5. The engine level: `Arcade/` is a workspace with `engine` as its home; its own rules and skills are
   set up by the session opened there.
6. A tracker adapter for the `corporate` preset: later.
7. A request to Flow itself (`flow:R1`) from a project outside any workspace that names this repo.
