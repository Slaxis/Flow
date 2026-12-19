---
name: hostile
description: The hostile review of a Flow project - a fresh agent that did not write the code gets only the files (3 at most), one angle and the command of the tests, and tries to break them. A bug needs a test that fails for the reason claimed, against something the project promises; the rest is a hypothesis or a design question. It changes nothing by itself. Use when the user runs /hostile <files or id>, asks for a hostile or adversarial review, to "tenta quebrar isso", to find bugs in old code by attacking it, or when /feature calls it before the merge. For whether the plan was kept, use /feature --verify; for the structure of the repo, /canon.
argument-hint: "<files | feature id> [angle]"
---

# /hostile <files | id> [angle]

Read `${CLAUDE_SKILL_DIR}/../flow/contract.md` first, then the project's `.claude/flow.md`.

Who writes the code is not a good reviewer of it: they carry their own premises and read what they meant to
write. So the review belongs to another context (decision 0012). Your job here is to choose what to hand over, keep
your opinion out of it, and check what comes back.

Called by `/feature` (its gate G2h), do sections 1 to 3 and go back to it with the result: what becomes of each
finding is said there.

## 1. Choose

- **The files: 3 at most.** Files typed by the author are taken as they are; more than 3 → ask which. With a
  feature's id, the source files of its diff (`git diff --name-only <integration>...<branch>`), the ones where a
  mistake costs most first: shared state, what others depend on, what writes. Tests, text, data and generated
  files are not the target.
- **The angle: one.** Of `angles.md` beside this file, and of the project's `.claude/hostile-angles.md` when it
  exists. The author's word wins; without it, the first row whose "when" the files meet. Read the files only as
  far as that choice asks.
- **The command of the tests,** from `flow.md`. None → say so: without it no bug can be confirmed, only
  hypotheses.

## 2. Hand over

The code must be committed. Make a worktree of that commit, outside the repo
(`git worktree add --detach <scratchpad>/hostile-<n> <commit>`), and give it to **one fresh agent** (never a
fork: a fork carries this conversation). Its brief is this text with the four blanks filled, and nothing else.
Do not explain the implementation, the plan or the change, and do not tell your suspicions: it contaminates the
reading.

```
Break this code. You are not asked whether it is good.

Folder: <worktree>. Work only there. Files under attack: <files>. Read whatever else you need.
Angle, the only one: <name>: <its "what to try">
Tests: <command>

Rules:
1. A bug needs a test that fails, and for the reason you claim. Write it in the style of the project's tests, run
   it, and read the failure: an import error or a wrong setup proves nothing. No red test, it is a hypothesis.
2. The test demands something the project promises: its docs, a comment, a name, a test that exists, or the
   behavior of the language. Quote the promise with its file:line. No promise, it is a design question, not a bug.
   The input is one that a real use could bring: a case that only breaks the letter of a sentence is a
   design question too.
3. Never change the code under attack, and never fix it. Only add tests, in one new file per bug.
4. Finding nothing is a valid result. Do not stretch a doubt into a bug to have something to show.
5. Stop at 5 bugs, or when the angle is spent. No network, no commit, nothing outside the folder.

Return, and nothing more:
BUGS: for each, `file:line`, the claim in one line, the promise quoted with its file:line, the path of the test,
the line of the failure.
HYPOTHESES: one line each, with what it would take to prove it.
DESIGN QUESTIONS: one line each.
TRIED: what you attacked that held, one line.
```

## 3. Check what comes back

You check, you do not defend. For each bug, in the worktree: run its test alone and see it fail; read the
failure against the claim; open the promise. The test is green, fails for another reason, or the promise does not
say that → it goes down to a hypothesis or a design question, and you say why. `git status` there: a change to a
file that existed is discarded, with the bug that needed it.

Copy the red tests to the scratchpad and remove the worktree (`git worktree remove --force`). The project's
folder is as it was.

## 4. Show, and stop

In the author's language, short:

1. One line: the files, the angle, the commit, and the count: `N bugs · N hipóteses · N perguntas`.
2. **Bugs**, numbered `H1, H2...`: what happens, in the words of someone who uses it; the promise; the test.
3. **Hipóteses** and **perguntas de design**, one line each, in the same numbering.
4. What was attacked and held, one line. Nothing found → say it plainly: it is a result.

Then stop. The author says which are bugs ("H1 sim, H2 não"). The accepted ones are fixed one at a time: one
commit per bug, its test in the same commit, the whole suite after it. On code of a closed release, they become
items (`/roadmap H1: ...`) and follow the plan.

Another round on the same files takes another angle and another agent, only when the author asks.
