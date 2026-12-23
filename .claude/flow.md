# Flow: what this project does differently

The skills of Flow, developed with Flow. The skills and the contract win where this file is silent.

## Where things live

- The skills: `skills/<skill>/SKILL.md`; the rules every skill reads first: `skills/flow/contract.md`.
- The script: `skills/flow/scripts/flow.py`, standard library only; its tests: `tests/test_flow.py`.
- The doc of decisions: `docs/decisions/`, one numbered file per decision (`0006-<slug>.md`, next free
  number), status and date on top. `docs/DESIGN.md` says how the whole fits; it is updated when a
  decision changes it.
- The plan: `docs/ROADMAP.md` (releases, packs, backlog) and `docs/CHECKLIST.md` (states and proofs).
- Installers: `install.ps1` (Windows), `install.sh` (macOS, Linux). Testers: `TESTING.md`. What an agent
  does when asked to install: `CLAUDE.md`.

## Ids

| Letter | Area |
|---|---|
| `F` | what the skills and the script do: a rule, a flag, a state, an output |
| `T` | the tools around them: tests, installers, the package, the docs for testers |

`T1` is the hand test.

## How a change is written

1. The rule first, in the file that states it: `contract.md` when every skill follows it, the skill's
   `SKILL.md` when only one does. Skills are in English; what they tell the author is in his language.
2. A change to `flow.py` comes with a test in `tests/` whose name reads like the rule.
   **The example goes first** ([D] 2026-12-17, "tu acha viavel mantermos um exemplo mock? ele fica só aqui
   no desenvolvimento" and "rally"): a change to what `flow.py` reads or prints changes the Vila
   (`tests/example/`) in the same branch, so the example reaches the new case, and records its output again
   (`FLOW_REGOLD=1 python -m unittest tests.test_example`). The diff of `tests/golden/flow/` is part of the
   change and is read before the commit. A case seen in a real project enters the Vila invented, never copied.
3. A change that bends a rule of the contract or a past decision gets a new decision file.
4. The repo is made to be public: it tells no story of where Flow came from, and carries nothing private of
   its author: no address, no folder of their machine, no name of a tester, a client or a project of theirs. A case
   seen in one of those enters with an invented name. The terms that must never appear are in `.claude/scan-terms.txt`, local and never committed; `scripts/build.py` scans every commit
   with them, and a commit is checked against them before it is made.

## Validation

`python -m unittest discover -s tests`, all green. Before a package, `python scripts/build.py` runs it
again with the provenance scan.

## Version and build

- The version is `skills/flow/VERSION`. Each feature or batch moves `z`; the first after a release
  closed moves `y` (contract, section 5). The same commit adds the version's row on top of `docs/CHANGES.md`:
  the ids and what someone using Flow sees, in Portuguese (a test fails without it).
- The build: `python scripts/build.py`, from a clean tree. It stops on a change not committed, a red
  suite or a term of the scan; otherwise it writes `dist/flow-<version>.zip` and removes the older zips.

- When a release closes (`/release --close`): ask the author for the unique cloners and visitors of Insights > Traffic,
  run `python scripts/exposure.py --cloners <n> --visitors <n>` and put what it says in the report. A level it turns on
  brings its items to the top of the track (decision 0020). No numbers at hand → run it without them.

- How people get a release, for the last line of the message of `/release --close` (T68). Their Flow follows GitHub:
  "Não precisa fazer nada: ele se atualiza sozinho." It came from a zip, or they never had it, one sentence to paste in
  Claude Code: "Leia o README de https://github.com/Slaxis/Flow e instale o Flow para mim." Not known who has which →
  both messages, each in its block.

## The hand test (T1)

`dev` stays checked out in this folder, and the skills installed on this machine are links to it: every
project here already runs `dev`. Trying a version is using it in a real session (Engine, a game, a client
project). Its notes, and the notes of testers, come in through `/test-notes`.

## Commits

In English, starting with the ids (`F3: ...`), ending with the attribution line the session gives.
The author of a commit is the `noreply` address of GitHub
(`git config user.email`, in this repo).
Pushes, tags and PRs only with `--act`, or when the author runs them himself.

## Subagents

One writer: `flow.py` and the skills are small and tied together. Subagents only read (a review, a check
of the docs against the code).

## Closing report

The template of `/feature`, in Portuguese. "Para quem mexe" names the skill or the function changed.
