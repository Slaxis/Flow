# 0034: a version closed is a version kept

Status: accepted · 2027-01-01 · built with F256; it bends "never tag without `--act`" (contract, section 3) where there is no remote

## Where it came from

- In the round of T109 a release was approved and closed in the plan, and the merge and the tag were left to another command. Nothing asked for it again: the next
  build went on top, and that command, typed later, would have carried what nobody tested.
- [D] 2027-01-01 · the author followed the recommended answer: with no remote, the words that close a release already keep it.

## The decision

- **What is closed and not kept is the next step,** before anything new, the same in `--next`, `--auto`, `--leap` and the table of the release.
- **With no remote, closing keeps it:** the merge in `stable` and the tag are made there, by `flow.py --keep`. Nothing leaves the machine, so there is nothing to
  publish in the author's name.
- **With a remote nothing changes in who publishes.** The step stops and names the one command. To who wants only the result it asks for one
  sentence, `/flow keep the version`, and that sentence is the command, typed. [P]
- **What is kept is the commit of the close,** not the tip of the branch. When the code changed between the version tested and the close, it is not
  what was tested: Flow stops and says which files. A page of notes (`.md`), the plan and Flow's own files are not code. [P]
- **The commit tested** is where the version was born, or the last batch the ledger recorded in it before the approval; in a library proven by who uses it, its rc. [P]
- **Read from git, every time:** `stable`, here or on the remote, has the version when its version file or its plan is at it or past it, or when it holds the tag or the commit the
  ledger names. Only the last closed release is asked for: it carries the older ones.
- **A missing tag is not asked for** when the version is already in `stable`. Whoever merged by hand may not want one. [P]
- **No checkout:** the folder and what the author has not committed stay as they are. A stable branch with something of its own, one open in a folder, and a tag
  that names something else stop it. Nothing is forced, and no tag is moved.

## What it costs

- A project with a remote whose author closes versions and does not publish them meets the same stop until they do.
- A merge made on the remote is seen only after a `git fetch`: the skills run one before they repeat the stop.
