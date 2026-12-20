# 0014: Flow from GitHub, and it updates itself

Status: accepted · 2026-12-20 · built 2026-12-20 (F73, F50, T50)

## The author's words

- [D] 2026-12-18 · "quando eu soltar um release na main, eu tenho q ficar mandando pra todo mundo o zip?"; "1 publico
  2 sozinho quando seguro"
- [D] 2026-12-20 · "liberei o repo pra public pq vale a pena fazer um release pra galera, já com o auto-install
  apontando pro gitub"

- [D] 2026-12-20, later · "movi o repo pra private ate que a gente tome medidas": point 1 waits for the pack P46. While
  the repo is private, the one line and the daily check find nothing.

## What was decided

1. **The repo is public** and `main` is what people install. This ends the private repo of 0001 and the zip as the
   way to send it; the zip still builds, for who has no way to clone.
2. **One line installs it.** The installers know when they run with no folder of Flow around them (`irm | iex`,
   `curl | sh`): they clone `main` into `~/.claude/flow` and run the installer of the clone. The same line later
   brings the clone up to date. [P] The place: beside what Claude Code keeps, in no folder of the user's.
3. **It updates itself, when it is safe.** The installer adds a hook to the start of a new session
   (`update.py`). At most once a day it asks for the newest `v*` tag. A release is a tag that is on `main`: a commit
   on `main` with no tag, or a tag somewhere else, is none.
4. **Safe** is a clone on `main`, with no change not committed, and the tag straight ahead of it. In any other case
   nothing is touched, and the user is told once for each release. A failure is silent.
5. **It can be turned off** (`update.py --off`), and an install does not turn it back on [P].

6. **What is private stays out** (P46): the address of the author, the names of testers and of the author's other
   projects, and their folders. The history was written again without them on 2026-12-20, before the repo opened for
   good: the ids of the commits changed, and the names of the projects in `research/` and in the plan are invented.
   The numbers are the ones measured. `scripts/build.py` holds it.
7. **The license is MIT** ([D] "1 sim").

## What follows

- Whoever can push a tag to `main` of this repo changes what runs on the machine of everyone who installed it. The
  account of the author needs two-factor authentication, and `main` a rule against a forced push.
- The author's own checkout is on `dev`, so it never moves by itself.
