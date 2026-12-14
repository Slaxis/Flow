# 0004 · `--no-test`: a batch with no hand test

**Superseded by 0008** (2026-12-14): bare, a batch no longer asks for a hand test; `--release` does.

2026-12-03 · the author: "adiciona um parametro --no-test q eu vou usar as vezes quando nao eu nao precisar testar"

**Decision.** `/feature --no-test` builds as always (the tests, the suite, the validation, the measurement) but
does not ask the author to try the batch: its report has no **Teste** steps and ends with `/feature` (the next of the list). The
features wait in `dev`, and the next `/test-notes` covers them with the rest.

**What it does not open.** The automated tests are never skipped: the flag is about the author's time, not the
machine's checks. G4 stays: a release goes to `main` only after a hand test of the dev build that carries it.

**Why.** Some batches have nothing to try by hand (a test suite, a doc, a refactor the suite already proves), and
a hand test asked for each of them only piles up `/test-notes` the author does not need.

**`flow.py --next`** (0.3.2). A build in `dev` waiting for its hand test no longer stops the work: `--next`
names the next thing to build and adds one line with what waits in `dev`. It asks for the hand test first
only when nothing is left to build, or when an open release has its whole scope in `dev` and waits only for
the test to close.
