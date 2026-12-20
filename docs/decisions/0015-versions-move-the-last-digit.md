# 0015: a feature moves the last digit, a release opens the next

Status: accepted · 2026-12-20 · built 2026-12-20 (F90)

## The author's words

- [D] "agora eu vou seguir o flow fidedignamente, enquanto tiver no feature a feature vamos incrementando o ultimo digito e so depois do release close abre o teste. isso vale pro modo manual, acerta isso pra valer pra tudo".
- [D] "Fecha e abre o próximo", to: "the release closes with the number tested, and the first feature after it opens
  the middle number".

## What was decided

1. **Every feature or batch merged into the integration branch moves `z`,** in the three modes and with `ship: pr`
   or `direct`. Until 0.11.4 a batch moved `y`, so one release went through several of them (0.9.7, 0.10.0, 0.11.0).
2. **The hand test is asked when the release is composed** (`/feature --release`, `/release --plan`), never after
   each feature or PR: their **Teste** steps wait for it.
3. **The release closes with the version tested:** the tag is the number the author tried.
4. **The first merge after a closed release opens the next one:** it moves `y` and zeroes `z`. So `y` counts the
   releases, and `z` the steps inside one.

## What it changes

- The contract, section 5; `/pr`, which moved `y` for several PRs merged at once and asked for the test after each
  merge; `/release`, which says the next merge opens the next number; `docs/DESIGN.md`.
