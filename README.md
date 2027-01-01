# 🌊 Flow

[![Flow: a wave and a wish](docs/flow.png)](https://slaxis.github.io/Flow/)

A set of agent skills for [Claude Code](https://code.claude.com) that carries one software process, from
plan to release, for a developer working with a coding agent: alone, or with a team. You say what you
want and test what it built; Flow plans, builds, keeps the plan and asks for your test.

**New here?** Open `flow-cheat-sheet.html` (one screen, in English and Portuguese): a wish, how to install, and the three commands to get by.
Lost among the commands? `flow-commands.html` (English and Portuguese) starts with a map: what you want, and what to type. How it works inside, as two control loops with their equations, is in `flow-controller.html` (English and Portuguese). Testing it? `TESTING.md` says what to do and what to send back.

## Day to day

```
/flow <ideas>              in a new project it asks three things first, shows what it understood and waits for your yes; then it builds the first piece and stops for your test
/flow init                 only to choose how the project works (alone, in a team, step by step)
/flow yes                  approves the plan waiting for you (in semi); /f alone does the same
/flow <what you felt>      after testing: your notes become the next items, and it goes on
/flow                      where you are, or the next step
```

`/f` is short for `/flow`: `/f <text>` is `/flow <text>`, and `/f` alone means go on. The arguments of
`/flow` are English words; what you write after them, in any language.

**Three levels, one switch.** `/flow auto` (a new project's default): one iteration at a time, you only
test. `/flow semi`: it stops for your yes on the plan of each release and on each pack before building it. `/flow manual`:
it shows where you are and you run each skill. Move between them as the project moves: auto to prototype
fast, semi and manual to work the details. `/flow doctor` shows the health of the code across the releases: the
history of each measure and the smallest sequence of remedies. `/flow help` makes every stop say, in plain words, why it
stopped and where you are in the cycle; `/flow help off` takes it out. Who answers "never" to "do you program?" reads only the result: no measure of the code, no name of a
branch, and one thing to do at the end. `/flow config
--subagents` keeps a flag on in the project, in any level; `/flow config` shows what is on. `/flow config
--effort low` turns every extra off in one word (`high` turns them all on; `medium`, the default, is today's Flow).
`--high attack`, typed in one call, raises only that station of the build (`attack`, `check`) to what `high` does.
`/flow config --language pt` changes the language Flow prints in for that project: English (`en`) or Portuguese
(`pt`). A new project starts in the language you write in. `/flow config --remedy late` makes the doctor speak later
in that project (`early`, `standard`, `late`; with none it follows the effort), and `off` stops it from asking and
from holding a close: the alert stays in every report. `/flow cases character: Ana, Rui; job: smith, doctor` says what varies in
your test; `/flow cases` shows which cases were already played, read from your notes. `/flow roll` picks the one to play now and says why.

## The cycle

```
            /roadmap              /feature            /pr              /release --close
 ideas ──────────────► todo ─► doing ─────► built ─────────► review ─► dev ─────────────► done
 a release ──unfolds──┘                                                │ canon measured,   │
        ▲                                                              │ tested by hand    ▼
        ├──────────────── /test-notes: the notes become items ◄────────┘              /flow doctor
        └──────────────── /canon <remedy>: the remedy becomes items ◄── a remedy is due ───┘
```

- **release ⊃ pack ⊃ feature.** A feature is one idea, one branch; PR-sized only where the project sets
  a size. A release is either planned from above (a tracker, a client) and unfolded, or harvested from
  what was built.
- **Every release is measured.** When a release is composed, Flow measures its canon: the versioned files that
  define the system (requirement, code and tests). `/flow doctor` reads those measures across the releases and
  says when a remedy is due; the remedy (`/canon <remedy>`) proposes items for the plan, as the notes of your
  test do. When one is due every report says so, and `/flow` asks before starting anything new (in `auto` it
  applies the first remedy). What could not be read is said so, with ⚪ and no number, and asks for no remedy. A no is kept and the alert goes on; at urgent a release closes only with your yes.
- **The tree shows the modules.** Folders are the namespace, files are the objects: one class per file, named after it. Flow
  builds this way in every project, and when a batch closes a script names each file or folder that batch left otherwise. A new project of a kind Flow has a recipe for (today, a web app) is born in
  its folders, and the plan of the start says in one line how it is arranged; one that already grew is led there by the items of `/canon modularize`.
- **🔒 Never without you.** Nothing is pushed, opened or written in your name without `--act`, and a
  release closes only after your hand test. A skill run alone stops for your yes; `--dont-ask`,
  `--release`, `--delegate`, `--subagents`, `--verify` and `--tracker` each open one thing. With `/feature [F1, F2]
  --delegate` one agent plans and builds the whole batch, and only its report comes back. With `--subagents` the
  plan shows how many agents and what each one builds, by the cheapest split; `--subagents max` asks for the most
  parallel one.
- **The project wins.** The skills are generic; a project's `.claude/flow.md` says what it does
  differently.
- **The numbers come from a script.** `skills/flow/scripts/flow.py` reads the plan and git, and spends no
  model tokens: the piles, the next step, the priority list, the ledger of each batch and what it really
  cost (`flow.py --energy`: by mode and effort), each batch as state, action and reward (`flow.py --turns`), how satisfied the
  author was with each test, and the canon of each release.
- **One Flow, the project decides how.** `/flow init` asks who works there and fills the few fields that
  differ (`indie`, `client`, `team`, `corporate`: PRs or not, reviews, a tracker).
- **Several projects, one writer each.** In a workspace, a game asks its engine for a change with a row of
  its own roadmap, the engine adopts it, and the script says where it stands. An rc of the engine (a tag
  `v1.2.0-rc2`) is proven by the games that use it: the hand test of each game records its verdict, the engine sees
  who moved, tested and said ok, and closes on the ok of the games it names as `provers`.

## Skills

| You want to | Skill | What it does |
|---|---|---|
| know the next step | `/flow` | runs the next step (auto, semi) or shows where the plan stands (manual); help; `/flow init`; `/flow doctor` says how healthy the project is |
| say "yes, go on" | `/f` | short for `/flow`; alone, `/flow yes`: go on |
| give an idea | `/roadmap` | collects ideas into the backlog, or unfolds a release; ends with the next 10 |
| see the plan | `/checklist` | a release, pack, feature or batch, read-only |
| jot something down while it works | `/note` | keeps one loose note while Flow works, word for word, with no analysis; alone, it lists the ones waiting |
| tell what you thought of the test | `/test-notes` | turns the notes of a hand test into the plan, with the loose ones `/note` kept |
| group the next features into batches ready to run | `/pack` | reads which files each one touches and proposes the packs of the next release, each with an id, a name, what it brings and what it waits for, with the graph of who waits for whom and the pipelines, the ways to run them all, with one suggested. `/pack yes` writes them in the plan, where they stay the same until the release closes. From then on `/pack` shows the table of the release, a line for each pack: what is done, what comes next, what waits, and for what. It builds nothing; `/pack P1 --show` opens a line, with the graph of its features and its story; `/pack P1` builds that pack only, `/pack [P1, P3]` two at once, with the flags of `/feature`, and the report ends with the table updated |
| build one feature, or a batch | `/feature` | plans, then builds, a feature or a batch; a feature that changes code goes through the hostile review before `dev`; `--delegate` gives the whole batch to one agent |
| build everything up to a point | `/leap` | moves the pointer of the release to a feature and builds everything up to it, one by one or all at once by the mode, then asks for the hand test; alone, it shows the track, the order the features are built in |
| open and follow PRs | `/pr` | opens, follows and merges the PRs into the integration branch |
| see the releases to come, and close the version you approved | `/release` | alone, it shows the map: every open release, one line each, in the order they will be built, with its id (`L1`), what one will notice and the next one marked; `/release L2` opens one. It also plans and closes a release, after the hand test. A closed version is kept before anything new is built: in a repo with no remote it is merged and tagged right there; with one, Flow reminds you of the command until it is published |
| review how the code is organized | `/canon` | an engineering review of a repo's canon, ending with the `/roadmap` that turns its findings into items; `/canon <remedy>` (modularize, simplify, test, prune) proposes the items that bring a measure back |
| try to break code or a research | `/hostile` | alone, it sweeps the project and offers 5 attacks to choose from; with files, a fresh agent that did not write the code tries to break up to 3 of them, one angle at a time, skipping what it already found; a bug comes with a test that fails, and enters the plan by itself, prioritized. With a research (`/hostile docs/research.md`), two agents look for the source that contradicts it and for what is missing |

## Install

```powershell
irm https://raw.githubusercontent.com/Slaxis/Flow/main/install.ps1 | iex
```

```sh
curl -fsSL https://raw.githubusercontent.com/Slaxis/Flow/main/install.sh | sh
```

The first is for Windows, in PowerShell; the second for macOS and Linux. It clones this repo into
`~/.claude/flow` and links its skills into `~/.claude/skills`; a skill of the same name already there is moved to
`~/.claude/skills-backup-<date>` first. Then `/reload-skills` in Claude Code and, in a repo or an empty folder,
`/flow init`. Requires Python 3.10+ and git; `gh` lets `/pr` open and merge PRs itself.

**It updates itself.** Once a day, when a session starts, Flow looks for a new release and follows it, if your
clone is on `main` and you changed nothing in it; otherwise it only tells you. After an update, the first command of
Flow opens with what changed, from the version you had. The installer adds that as a hook in
`~/.claude/settings.json`. To stop it: `python ~/.claude/skills/flow/scripts/update.py --off`.

**Is it safe?** `SECURITY.md` says what Flow runs, reads, writes and calls on your machine, who can change that,
and how to turn the update off. Or ask Claude Code, in any language.

To install from a folder of your own, clone the repo there and run its `install.ps1` or `install.sh`; with
`-Uninstall` or `--uninstall`, they take out the links that folder made, and the hook with them. Or open Claude Code in the clone and say
"install flow", "update flow" or "uninstall flow".

## Layout

```
skills/<skill>/SKILL.md       the skills
skills/flow/contract.md       the rules every skill reads first
skills/flow/scripts/flow.py   the commands: what each option of the script runs
skills/flow/scripts/sources/  what Flow reads from outside itself: the words of each language, a file of one JSON per line, git
  lines.py                    a file of one JSON per line, read so that a damaged line loses no other
  gitwatch.py                 what git and gh prove of the plan, for --sync
skills/flow/scripts/project/  what a Flow project is: its folder, its workspace, its plan, its track and its loose notes
  project.py                  a project: its folder and its flow.json
  workspace.py                the folder above several projects, and their names
  plan.py                     the plan, read from the roadmap and the checklist
  page.py                     a page of the plan, changed row by row
  releases.py                 the open releases, and the features their packs took
  recipe.py                   which ready arrangement its flow.md names
  tables.py                   the markdown tables of the plan
  version.py                  the versions a text names
  track.py                    the order of the features, and the pointer of the release on it
  notes.py                    the loose notes of /note
skills/flow/scripts/ledger/   the ledger of a project: the file, and what each batch in it really cost
  ledger.py                   the file of the ledger: a line kept, the lines read back
  energy.py                   what a batch really cost, in tokens, read from the sessions on this machine
skills/flow/scripts/health/   how a project is: what the hand tests say, the score of its canon, the doctor that reads it across the releases
  satisfaction.py             what the hand tests say: the satisfaction, the quality of the instructions
  scoreboard.py               the line of a batch, the canon's block and score, the quadrant
  doctor.py                   the health of the canon across the releases: the dossier, the episodes of alert, the treatment
skills/flow/scripts/turn/     a batch as a turn: the block its report opens with, and every turn read back from the ledger
  turn.py                     the block a report opens with: what a batch asked, changed, cost and left
  history.py                  each batch as state, action and reward, read back from the ledger
skills/flow/scripts/case/     the case of a hand test: what varies, what was played, and the die that picks the next one
  cases.py                    what varies in the hand test, and which cases were already played
  die.py                      which case to play now, and why
skills/flow/scripts/pack/     the next features in packs: the cut, its screen, the packs in the plan, what runs, how a batch is shared out among agents
  blocks.py                   the blocks of /pack: what goes together, and what may run at the same time
  round.py                    what the last hand test asked for and is not built yet
  table.py                    the table of a release: a line for each pack, and the one that comes next
  show.py                     one pack opened: the graph of its features and its story
  packview.py                 the screen of the cut: the graph, the name and the story of each pack, the pipelines
  proposal.py                 the proposal of /pack while it waits for your yes
  cut.py                      your yes: the packs written in the roadmap
  forecast.py                 the files foreseen for each feature, kept on this machine
  run.py                      the command of /pack P1
  split.py                    how a batch is shared out among agents: the cheapest split, or the most parallel one
skills/flow/scripts/release/  what a version owes others and what proves it: the rc of a library, the hand tests, the requests between projects
  proof.py                    what proves a version: the hand tests that let a release close
  keep.py                     the last closed version, kept in the stable branch exactly as you tested it
  asks.py                     what the projects of a workspace ask of one another
  rc.py                       the rc of a library, read from its tags: who uses it, where each stands, what its test said
skills/flow/scripts/step/     the next step: what each effort turns on, what the project keeps, and the step itself
  settings.py                 what a project keeps: the preset, the flags, the effort, the remedy, the language
  steps.py                    the next step, for --next and for --auto
  engines.py                  reads engines.json: what each station runs in a call
skills/flow/scripts/screen/   what the calls that only read print
  screens.py                  the header, its details, the workspace, the plan of a release
skills/flow/energy.json       how much each kind of token weighs
skills/flow/engines.json      the stations of a build and what each effort puts in them
skills/flow/scripts/update.py   the daily check for a new release, run by a hook
skills/hostile/angles.md      the angles of the hostile review
skills/hostile/research.md    how a research is attacked: the proofs, the two angles, the verdict
skills/hostile/scripts/targets.py   where an attack pays most, what was already attacked, and what is already known
skills/canon/remedies/        the recipes of the four remedies the canon's scoreboard calls
skills/canon/recipes/         how each kind of application is arranged: its layers, and when each one is worth it; today, a web app
flow-cheat-sheet.html         the cheat sheet, one screen in English and Portuguese: a wish, the installation and the tips
flow-commands.html            every command, one landscape page in English and Portuguese: the map of what you want and what to type, two examples, the words
flow-controller.html          Flow as a controller, for the technical reader: the two loops and their equations, in English and Portuguese
TESTING.md                    for the people trying it: what to do, what to send back
SECURITY.md                   what Flow does on a machine, who can change it, how to stop the update
CLAUDE.md                     what the agent does when asked to install or update Flow, or whether it is safe
docs/CHANGES.md               what changed, one line per version
docs/flow.png                 the picture of the first screen, at the top of this page
LICENSE                       MIT
```

Only these travel in the package for testers. The repo also keeps:

```
tests/                        the tests; the CI runs them on Windows, macOS and Linux
index.html                    the site: the same first screen; GitHub Pages serves it from `main`
scripts/build.py              the package, the pages to send and a picture of the cheat sheet, in dist/
scripts/locks.py              which lock of this repo is on, asked of GitHub with no login
scripts/exposure.py           how exposed this repo is, and the security level that turns on (scripts/levels.json)
docs/DESIGN.md                the design
docs/decisions/               one file per decision
docs/ROADMAP.md               Flow's own plan, kept by Flow
research/                     the author's research on agentic software engineering, with the canon as its object
research/canon-theory.md      the canon theory; canon-theory-folha.html is the simple version, on one page
```

## Status

In use by its author and a few testers; the version is in `skills/flow/VERSION`, and `docs/CHANGES.md` says what
each one brought. Something broke, or got in your way? Open an issue, in any language.

MIT: use it, change it and share it, keeping the notice of `LICENSE`.
