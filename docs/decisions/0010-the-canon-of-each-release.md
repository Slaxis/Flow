# 0010 · The canon of each release

[D] 2026-12-14 · the author: "quando rodar o canon? rodar a toda feature acho pesado. Mas acho que junto
com o test-notes é bom porque vão vir inputs da versão de fora e inputs do canon, sobre oq evoluiu no
sprint. Dai o roadmap vem com impressão do tester e vem com otimização do canon."

**Decision.** When a release is composed (`/feature ... --release`), `flow.py --canon "<release>"` runs
`canon_stats` over the project and writes one line in the ledger, `kind: canon`: the release, the
version, the head and the canon's summary. It prints what changed since the canon line before, each
measure judged by its principle (a smaller closure is better, a wider test reach is better): 🟢 better,
🔴 worse. `/release --close` runs it only when the version has no canon line yet.

**In the triage.** Each 🔴 measure is a note of the canon (C1, C2...) in the `/test-notes` of that release,
triaged like the author's. Only what got worse becomes a note; what got better is one line of the report.
The canon's notes never count in the satisfaction `S_t`: the satisfaction is the operator's
(`research/canon-theory.md`).

**Why one ledger.** The canon line stays out of git like the rest of the ledger, and the readers to come
(F10, F4) read one file per project, telling the lines apart by `kind`.

**Measured.** `canon_stats` takes under half a second on Engine (108 source files), so a canon per release
costs nothing a batch would notice.
