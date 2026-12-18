---
name: f
description: Short for /flow. /f <text> is /flow <text>; bare /f is /flow yes - go on - which approves the plan waiting in semi, or else runs the next step. Use only when the user types /f.
argument-hint: "[notes | ideas]"
disable-model-invocation: true
---

# /f

Short for `/flow` (F30). Read `${CLAUDE_SKILL_DIR}/../flow/SKILL.md` and do what it says, as if the author
had typed:

- `/f <text>` → `/flow <text>`.
- `/f` alone → `/flow yes`: go on. A plan of `semi` waiting for the author is approved (`--go`); with none
  waiting, `--go` changes nothing and it is the next step of `/flow`.
