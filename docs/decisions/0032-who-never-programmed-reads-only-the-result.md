# 0032: who never programmed reads only the result

Status: accepted · 2026-12-31 · [P], for F255, from the rounds of T107 and T109

## Where it came from

- The start asks "do you program?", and "never" and "a little" both left `explain: plain`. So somebody who never programmed got the canon, `S̄`,
  the state `dev` and "test the build of `dev`", with more than one thing to do at the end.

## The decision

- **The answer "never" is kept as `explain: result`** in the `flow.json` of the project: a third value of a field that every report already
  obeys. "A little" stays `plain`. Nothing changes in a project that has `plain`.
- **The script leaves it out, not only the skill.** `flow.py` prints the header, the block of the turn, the canon of a release and the
  notes of a test without the canon, `S̄` and the name of a branch. A text that names one has a second form in the language, `key.result`.
- **All is measured and kept as before.** The ledger is the same, and changing the value shows everything again.
- **The alert of the doctor leaves the header** (F167 had it in every one): in `auto` the loop applies the remedy by itself, and where it
  cannot, `flow.py --next` asks for it as the one step there is.
- The report ends with one request. The rule is in the contract, section 9, over the template of any skill.

## What it costs

- A seventh row of the block is not there, so two people of the same project would compare different screens.
- What a skill writes by itself, and not by the script, still depends on its reading the contract.
