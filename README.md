# Flow

A set of agent skills for [Claude Code](https://code.claude.com) that carries one software process, from
plan to release, for a developer working with a coding agent: alone, or with a team.

**New here?** Open `flow-cheat-sheet.html` (one page, in Portuguese): how to start, the commands in order,
a new project and an existing one. Testing it? `TESTING.md` says what to do and what to send back.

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
- **`/flow` does it for you.** In `mode: auto` (a new project's default), bare `/flow` builds the next
  pack, composes the release and asks for your test; `/flow <notas>` triages what you felt and goes on.
  `mode: semi` stops first for your yes on the plan of each release; `/flow --manual` shows where you
  are and you run each skill. Move between the three as the project moves.
- **🔒 Never without you.** Nothing is pushed, opened or written in your name without `--act`, and a
  release closes only after your hand test. A skill run alone stops for your yes; `--dont-ask`,
  `--release`, `--subagents`, `--verify` and `--tracker` each open one thing.
- **The project wins.** The skills are generic; a project's `.claude/flow.md` says what it does
  differently.
- **The numbers come from a script.** `skills/flow/scripts/flow.py` reads the plan and git, and spends no
  model tokens.
- **One Flow, the project decides how.** `/flow init indie | client | team | corporate` fills the few
  fields that differ (PRs or not, reviews, a tracker); `mode` says whether `/flow` runs or shows.
- **Several projects, one writer each.** In a workspace, a game asks its engine for a change with a row of
  its own roadmap, the engine adopts it, and the script says where it stands.

## Skills

| Skill | Does |
|---|---|
| `/flow` | where the plan stands and what to run next; help; `/flow init` starts Flow in a repo |
| `/roadmap` | collects ideas into the backlog, or unfolds a release; ends with the next 10 |
| `/feature` | plans, then builds, a feature or a batch |
| `/pr` | opens, follows and merges the PRs into the integration branch |
| `/release` | plans and closes a release, after the hand test |
| `/test-notes` | turns the notes of a hand test into the plan |
| `/checklist` | a release, pack, feature or batch, read-only |
| `/canon` | an engineering review of a repo's canon |
| `/f` | short for `/flow`; alone, `/flow yes`: go on |

## Install

```sh
git clone https://github.com/Slaxis/flow
powershell -ExecutionPolicy Bypass -File flow\install.ps1    # Windows: junctions in ~\.claude\skills
sh flow/install.sh                                         # macOS, Linux: symlinks in ~/.claude/skills
```

Or open Claude Code in the folder and say "install flow": `CLAUDE.md` tells the agent how.
Then, in a repo, `/flow init`. Requires Python 3.10+ and git; `gh` lets `/pr` open and merge PRs itself.
A skill of the same name already installed is moved to `~/.claude/skills-backup-<date>` first.

## Layout

```
skills/<skill>/SKILL.md       the skills
skills/flow/contract.md       the rules every skill reads first
skills/flow/scripts/flow.py   the plan, the piles, --next, --sync, the ledger
TESTING.md                    for the people trying it before it opens
flow-cheat-sheet.html         the cheat sheet, one landscape page in Portuguese: how to start, the flow, two examples
CLAUDE.md                     what the agent does when asked to install or update Flow
docs/CHANGES.md               what changed, one line per version
```

Only these travel in the package for testers. The repo also keeps:

```
tests/, scripts/build.py      the tests, and the package in one command
docs/DESIGN.md                the design
docs/decisions/               one file per decision
research/                     the author's research on agentic software engineering, with the canon as its object
```

## Status

Private, in use by its author; the version is in `skills/flow/VERSION`. It opens when the process holds in
more than one project.
