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

Built by F22; the contract, the README, the DESIGN and the cycle diagram change with it.
