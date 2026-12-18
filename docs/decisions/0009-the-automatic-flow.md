# 0009 · `/flow` is automatic; `--manual` is the process by hand

[D] 2026-12-14 · a tester: "eu quero o modo autopilot que ele vai decidindo por mim, muito trabalho ficar
falando: ok". The author: "o /flow puro deveria ser o automático e o que eu estou fazendo agora ser o
/flow --manual".

**Decision.** Bare `/flow` reads where the project stands and takes the next step itself, with the same
skills: `/flow init`, `/roadmap`, building and composing a release (`/feature ... --release`), asking for
the hand test, triaging the notes (`/test-notes`), taking the recommended answers. `/flow --manual` is
the Flow of before: it shows where you are and you run each skill, with a yes at each plan. The mode is kept
per project in `flow.json` (`"mode": "auto" | "manual"`); `/flow init` asks, and a new project starts
automatic.

**The principle, split.** "Bare is the most conservative run" becomes two rules:

- **Never without the author, in any mode:** nothing is published or written in their name (push, PR,
  merge, tag, tracker) without `--act`; a release closes only after their hand test (G4). The automatic
  Flow also stops on red tests, a conflict, and a decision with no safe default. "Tem que ter ações que o
  flow automático não toma sem autorização dentro do processo. Ficam inclusive anotadas na documentação
  do flow (diagrama)."
- **Stopping for a yes** happens in `--manual` and in a skill run alone, as before; the automatic `/flow`
  does not stop.

[D] 2026-12-14 · "Por repo, fazer um prepare to autoflow e só aí ligar." The mode is switched on by
`/flow auto`, after a check of the repo: a 🔴 (a config warning, states git disagrees with, no hand-test
item, no test command in `flow.md`) keeps it off even with a yes; ⚠️ (`ship: pr`, a release with more
than 3 packs left, a dirty tree, an empty plan) switch it on with a yes. `/flow manual` switches it off
(F23).

**Three levels** ([D] 2026-12-14, the author after the first test of the automatic Flow): "full auto é
apenas 1 iteração: test notes / implementação. O semi-auto é test-notes / planning do release +
iterações curtas de ajuste / implementação. O manual é planning feature a feature." The author moves
between them as the project moves: "rápida prototipagem [no full auto] é legal, pq vc só dá feedback de
teste sem se preocupar muito. Daí depois, a gosto, dá pra ir descendo pra micrar melhor certas coisas da
implementação." So `auto` never stops for a plan (the release briefing, F24, is shown and the loop goes
on), `semi` stops for the briefing and for short rounds of adjustment (F25), `manual` stops at every
feature.

How it works now (F24–F28): `flow.py --auto` names in `brief` what a build is about to start, and
`--brief` prints its plan; in `semi` that is a stop, and `/flow sim` (`--go`) builds it. A release closes
only when the last notes of its version approve it and ask for nothing; notes that ask for changes are
built first, and the next version waits for its own test. `--subagents` and `--verify` typed with
`/flow` go to every build of the loop; `--act` and `--tracker` never do. The `Sₜ` line shows one face
per fifth, 😞 to 😄.

Built by F22; the contract, the README, the DESIGN and the cycle diagram change with it.
