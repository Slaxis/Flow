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
  what was tested: Flow stops and says which files. The contents are compared, not the history, so a branch rewritten with the same files serves. The plan, Flow's own
  files and `.gitignore` are not compared. A text (`.md`) that changed holds nothing, and the line that keeps the version names it: in a project whose
  product is text, the author decides. [P]
- **The commit tested is the one that approved it,** by the same rule that lets a release close. The author's last notes, when they leave no correction (when they did not say they approve, the close was
  the author's word): the line `--notes` writes keeps the commit it was typed at. Or the rc every prover of a library said ok to. Nothing else approves, and with neither Flow refuses. [P]
- **A line of notes of before this has no commit.** Then it is the last batch the ledger recorded in the version before those notes. With none, or with no notes at all, it is where the
  version was born: what changed since then may not have been tested. [P]
- **It is said before the close too:** code that changed after the approval makes the next step a new test, not the close. [P]
- **Read from git, every time:** `stable`, here or on the remote, has the version when its plan has it closed, or a later one, when it holds the tag or the commit the ledger
  names, or when its code is the one that was closed. The number in its version file alone says nothing: a branch may be born with a higher one. [P] Only the last closed release is asked for: it carries the older ones.
- **A missing tag is not asked for** when the version is already in `stable`. Whoever merged by hand may not want one. [P]
- **No checkout:** the folder and what the author has not committed stay as they are. A stable branch with something of its own (not a merge nor a squash of the work, which has the same files), one open in a folder, and a tag
  that names something else stop it. Nothing is forced, and no tag is moved.

## What it costs

- A project with a remote whose author closes versions and does not publish them meets the same stop until they do.
- A merge made on the remote is seen only after a `git fetch`: the skills run one before they repeat the stop.
