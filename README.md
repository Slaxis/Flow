# Flow

A set of agent skills for [Claude Code](https://code.claude.com) that carries one software process, from
plan to release, for a developer working with a coding agent: alone, or with a team. You say what you
want and test what it built; Flow plans, builds, keeps the plan and asks for your test.

**New here?** Open `flow-cheat-sheet.html` (one page, in Portuguese): how to start, the commands in order,
a new project and an existing one. Testing it? `TESTING.md` says what to do and what to send back.

## Day to day

```
/flow init                 once per project; in an empty folder it guides the first project
/flow <ideas>              it plans, builds the first piece and stops for your test
/flow yes                  approves the plan waiting for you (in semi); /f alone does the same
/flow <what you felt>      after testing: your notes become the next items, and it goes on
/flow                      where you are, or the next step
```

`/f` is short for `/flow`: `/f <text>` is `/flow <text>`, and `/f` alone means go on. The arguments of
`/flow` are English words; what you write after them, in any language.

**Three levels, one switch.** `/flow auto` (a new project's default): one iteration at a time, you only
test. `/flow semi`: it stops for your yes on the plan of each release before building it. `/flow manual`:
it shows where you are and you run each skill. Move between them as the project moves: auto to prototype
fast, semi and manual to work the details. `/flow help` makes every stop say, in plain words, why it
stopped and where you are in the cycle; `/flow help off` takes it out. `/flow config
--subagents` keeps a flag on in the project, in any level; `/flow config` shows what is on.

## The cycle

```
            /roadmap              /feature            /pr              /release --close
 ideas ──────────────► todo ─► doing ─────► built ─────────► review ─► dev ─────────────► done
 a release ─unfold─┘                                                   │ the author tests the
        ▲                                                              │ build of dev by hand
        └──────────────── /test-notes: notes become items ◄────────────┘
```

- **release ⊃ pack ⊃ feature.** A feature is one idea, one branch; PR-sized only where the project sets
  a size. A release is either planned from above (a tracker, a client) and unfolded, or harvested from
  what was built.
- **🔒 Never without you.** Nothing is pushed, opened or written in your name without `--act`, and a
  release closes only after your hand test. A skill run alone stops for your yes; `--dont-ask`,
  `--release`, `--subagents`, `--verify` and `--tracker` each open one thing.
- **The project wins.** The skills are generic; a project's `.claude/flow.md` says what it does
  differently.
- **The numbers come from a script.** `skills/flow/scripts/flow.py` reads the plan and git, and spends no
  model tokens: the piles, the next step, the priority list, the ledger of each batch, how satisfied the
  author was with each test, and the canon of each release.
- **One Flow, the project decides how.** `/flow init` asks who works there and fills the few fields that
  differ (`indie`, `client`, `team`, `corporate`: PRs or not, reviews, a tracker).
- **Several projects, one writer each.** In a workspace, a game asks its engine for a change with a row of
  its own roadmap, the engine adopts it, and the script says where it stands.

## Skills

| Skill | Does |
|---|---|
| `/flow` | runs the next step (auto, semi) or shows where the plan stands (manual); help; `/flow init` |
| `/f` | short for `/flow`; alone, `/flow yes`: go on |
| `/roadmap` | collects ideas into the backlog, or unfolds a release; ends with the next 10 |
| `/feature` | plans, then builds, a feature or a batch; a feature that changes code goes through the hostile review before `dev` |
| `/pr` | opens, follows and merges the PRs into the integration branch |
| `/release` | plans and closes a release, after the hand test |
| `/test-notes` | turns the notes of a hand test into the plan |
| `/checklist` | a release, pack, feature or batch, read-only |
| `/hostile` | alone, it sweeps the project and offers 5 attacks to choose from; with files, a fresh agent that did not write the code tries to break up to 3 of them, one angle at a time; a bug comes with a test that fails |
| `/canon` | an engineering review of a repo's canon, ending with the `/roadmap` that turns its findings into items; `/canon <remedy>` (modularizar, simplificar, testar, apagar) proposes the items that bring a measure back |

## Install

```sh
git clone https://github.com/Slaxis/Flow
powershell -ExecutionPolicy Bypass -File Flow\install.ps1    # Windows: junctions in ~\.claude\skills
sh Flow/install.sh                                         # macOS, Linux: symlinks in ~/.claude/skills
```

Or unzip the package, open Claude Code in the folder and say "install flow": `CLAUDE.md` tells the agent
how (and "update flow", later). Then, in a repo or an empty folder, `/flow init`. Requires Python 3.10+
and git; `gh` lets `/pr` open and merge PRs itself. A skill of the same name already installed is moved
to `~/.claude/skills-backup-<date>` first.

## Layout

```
skills/<skill>/SKILL.md       the skills
skills/flow/contract.md       the rules every skill reads first
skills/flow/scripts/flow.py   the commands: the piles, --next, --auto, --sync
skills/flow/scripts/plan.py   what a project is: its folder, its workspace, its plan
skills/flow/scripts/scoreboard.py   the ledger, the canon's block and score, the satisfaction, the quadrant, the remedy
skills/flow/scripts/gitwatch.py   what git and gh prove of the plan, for --sync
skills/hostile/angles.md      the angles of the hostile review
skills/hostile/scripts/targets.py   where an attack pays most, and what was already attacked
skills/canon/remedies/        the recipes of the four remedies the canon's scoreboard calls
flow-cheat-sheet.html         the cheat sheet, one landscape page in Portuguese: how to start, the flow, two examples
TESTING.md                    for the people trying it before it opens
CLAUDE.md                     what the agent does when asked to install or update Flow
docs/CHANGES.md               what changed, one line per version
```

Only these travel in the package for testers. The repo also keeps:

```
tests/                        the tests; the CI runs them on Windows, macOS and Linux
scripts/build.py              the package, the pages to send and a picture of the cheat sheet, in dist/
docs/DESIGN.md                the design
docs/decisions/               one file per decision
docs/ROADMAP.md               Flow's own plan, kept by Flow
research/                     the author's research on agentic software engineering, with the canon as its object
research/canon-theory.md      the canon theory; canon-theory-folha.html is the same on one page
```

## Status

Private, in use by its author and a few testers; the version is in `skills/flow/VERSION`, and
`docs/CHANGES.md` says what each one brought. It opens when the process holds in more than one project.
