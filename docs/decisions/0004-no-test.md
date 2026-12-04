# 0004 · `--no-test`: a batch with no hand test

2026-12-03 · the author: "adiciona um parametro --no-test q eu vou usar as vezes quando nao eu nao precisar testar"

**Decision.** `/feature --no-test` builds as always (the tests, the suite, the validation, the measurement) but
does not ask the author to try the batch: its report has no **Teste** steps and ends with `/feature --next`. The
features wait in `dev`, and the next `/test-notes` covers them with the rest.

**What it does not open.** The automated tests are never skipped: the flag is about the author's time, not the
machine's checks. G4 stays: a release goes to `main` only after a hand test of the dev build that carries it.

**Why.** Some batches have nothing to try by hand (a test suite, a doc, a refactor the suite already proves), and
a hand test asked for each of them only piles up `/test-notes` the author does not need.
