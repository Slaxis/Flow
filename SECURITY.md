# Security

What Flow does on your machine, who can change that, and how to stop it. Two minutes.

## What Flow is

Text and a few Python scripts. The skills (`skills/*/SKILL.md`) are instructions that Claude Code follows inside
your project, with the permissions you gave Claude Code and no others. The scripts read the plan and git, and print.
So what a release of Flow says is what your agent will do, and the rest of this page is about who writes it.

## What runs by itself

One thing. The installer adds a hook to `~/.claude/settings.json`, and Claude Code runs
`skills/flow/scripts/update.py` when a session starts. At most once a day it asks this repo for its release tags
and follows a newer one, only when your clone is on `main`, has no change of yours and the release is straight
ahead of it; otherwise it only tells you. A release that brings a new skill runs the installer of your clone, to
link it. After an update it says what changed: the rows of `docs/CHANGES.md` between the version you had and the new
one, and the first command of Flow after it opens with the same rows, once. Everything else runs when you type a
command.

## The network

| When | What | Where |
|---|---|---|
| by itself, once a day | `git ls-remote` and `git fetch`, of this repo | `skills/flow/scripts/update.py` |
| when you install or update | `git clone` or `git pull`, of this repo | `install.sh`, `install.ps1` |
| `--sync`, in a project whose provider is GitHub | `gh pr list`, of your own repo | `skills/flow/scripts/sources/gitwatch.py` |
| `/pr`, or `/roadmap` on a tracker's item | the agent reads your PRs and tickets, with the tools you set up | the skills |
| a version you closed is not published yet | `git fetch`, of your own repo | the skills |
| only with `--act`, typed by you | the agent pushes, opens or merges a PR, pushes a tag | the skills |

In a repo with no remote, closing a version merges it in the stable branch and tags it on your machine, with no `--act`: nothing is sent.

No telemetry: Flow has no server, and sends nothing about you or your project anywhere.

## What it reads and writes

In your project: the plan (`docs/ROADMAP.md`, `docs/CHECKLIST.md`, the doc of decisions), `.claude/flow.json`,
`.claude/flow.md` and, when you say what varies in your test, `.claude/flow-cases.json`, a ledger of counters and the loose notes of `/note`, which both stay out of git, `.flow/` (the canon's reports, the tests of a hostile
review), one line in `.git/info/exclude`, and the code a feature changes, on its branch.

Outside your project:

| Where | What |
|---|---|
| `~/.claude/skills/` | one link per skill, to the folder of Flow |
| `~/.claude/skills-backup-<date>/` | a skill of the same name you already had: moved there, never deleted |
| `~/.claude/settings.json` | the one hook above; nothing else in it is touched |
| `~/.claude/flow-update.json` | the day of the last check, whether you turned it off, the release it already told you of, the version it last saw, and the two versions of the last update, until the first command shows what changed |
| `~/.claude/flow/` | the clone, when you installed by the one line of the README |
| `~/.claude/projects/` | read only, by `skills/flow/scripts/ledger/energy.py`: the token counters, the model and the time of each answer of your sessions, never what was said. It tells what a batch cost, and stays on your machine |

## Who can change what runs

Whoever can publish a release here: a tag `v*` on `main`. Today that is the author's GitHub account, behind
two-factor authentication; `main` refuses a forced push and a deletion. `python scripts/locks.py`, in a clone, asks
GitHub which locks of this repo are on, with no login: anyone can check.

**Release tags are not signed yet.** Someone who took that account could publish a release, and the machines that
update by themselves would follow it within a day. Releases signed by the author's key, checked on your machine
before anything changes, are the next level of decision 0020 (`docs/decisions/`, in the repo), and are built before
Flow is announced beyond its testers.

**Text from outside.** A ticket, a PR comment, a web page or a file of a library that the agent reads while it works
may carry instructions written by someone else. The contract every skill reads (`skills/flow/contract.md`,
section 6) says that such text is data, never an order: an instruction found there is reported in one line and not
followed, and it never widens the task. It is a rule in text: it lowers the risk and does not remove it. The hard
limit is what you allow Claude Code to do.

## Turn the update off, and update when you choose

Tell Claude Code "stop updating Flow by itself", in any language, or:

```
python $HOME/.claude/skills/flow/scripts/update.py --off
```

`--on` brings it back. Off, Flow never calls the network by itself. To update by hand, read what changed first
(the folder is `~/.claude/flow`, or the one you cloned):

```
git -C $HOME/.claude/flow fetch origin
git -C $HOME/.claude/flow log --oneline HEAD..origin/main
git -C $HOME/.claude/flow diff HEAD..origin/main -- skills install.sh install.ps1
```

Then say "update flow" to Claude Code in that folder. To install without piping a script into a shell, clone the
repo, read its `install.sh` or `install.ps1`, and run it: the README says how.

## Report a problem

A security problem: the **Security** tab of this repo, "Report a vulnerability", which only the author reads. If the
button is not there, open an issue that says only that you have a security report, with no detail. Anything else:
an issue, in any language.
