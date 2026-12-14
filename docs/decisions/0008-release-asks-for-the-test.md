# 0008 · `--release`: the author tests releases, not batches

[D] 2026-12-14 · the author: "se eu to feature a feature vai acumulando até eu decidir testar. da leitura
do checklist eu posso decidir passar um array de features tipo /feature [X,..,Z] --release <--- isso aqui
monta o release e pede o test-notes".

**Decision.** Bare, `/feature` builds the batch, merges it into `dev` and ends with `/feature`: the batch
waits there with the rest. `--release` composes the release from what is in `dev` (whole packs, as
`/release --plan` harvests one), gathers the **Teste** steps of every feature in it, and ends with
`/test-notes <version>`. With no id, `/feature --release` builds nothing and only composes the release.
`--no-test` (0004) is gone: it is the default now.

**What does not change.** The automated tests, the validation and the measurement run on every batch. G4
holds: a release goes to `main` only after the author's hand test, through `/test-notes` and
`/release --close`.

**`flow.py --next`.** Features in `dev` do not stop the work: `--next` names the next thing to build and
adds how many wait in `dev` for `/feature --release`. With nothing left to build it points to
`/feature --release`; with a release already composed and its scope in `dev`, to the hand test.

**Next.** The canon of each release (F11) and the satisfaction of each hand test (F20) hang on this moment:
the release is where `C_t` and `S_t` are measured.
