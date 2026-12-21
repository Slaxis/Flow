# 0020: the locks follow the measured exposure

Status: accepted · 2026-12-21 · the levels are the author's; what turns each one on is [P] until the author says the numbers

## The author's words

- [D] 2026-12-21 · a tester, on 0.13.2: "agora que tá no github, tem risco de prompt injection do flow sendo atualizado
  automático na minha máquina?"; the author: "como que a gente garante SEGURANÇA MÁXIMA pros usuários do flow?"
- [D] 2026-12-21 · "por enquanto sim, acho que isso ainda não é um risco real pq ninguém conhece o flow ainda. temos q
  estar um passo à frente": Flow goes on updating by itself.
- [D] 2026-12-21 · "vamo estabelecer então os security levels [...] tá muito seguro agora, estamos com o ruleset que
  protege a main e esse é a parede mínima. concorda que a probabilidade de acontecer um incidente tem a ver com
  estatísticas que conseguimos medir dos repos? [...] tem 0 stats de uso nos repos. então eventualmente condicionar
  essas medidas de segurança pra quando a gnt realmente trackear o uso do repo".

## What was decided

1. **Security comes in levels.** A level is a set of locks and what turns it on. A level never goes down by itself.
2. **What the exposure measures, and what it does not** [P]. The chance that someone aims at Flow grows with how many
   people know it, and that is measured: who clones, visits, stars and forks the repo, and the first person the author
   does not know. Two risks do not grow with it, so their locks wait for no number: the author's account taken for a
   reason that has nothing to do with Flow (a password, a token), and a text from outside that the project of a user
   reads while Flow works there (a ticket, a page, a file of a library).
3. **One step ahead.** When what turns a level on is an act of the author (to announce Flow outside the circle of the
   testers), the level is built before the act.
4. **Flow measures nothing on the machine of who uses it.** The exposure is read by the author from what the host of
   the repo already counts. No telemetry, ever: the update stays the only call to the network that Flow makes by
   itself (`SECURITY.md` lists the ones a command of the user makes).

| Level | Turns on | The locks | Items |
|---|---|---|---|
| 0 · the wall | on since 0.13 | the rule on `main` (no deletion, no forced push); two-factor on the author's account; the update follows only a tag `v*` merged in `main`, by fast-forward, never over a change of the user, and `--off` stops it; nothing is published without `--act` | done |
| 1 · the base | now, with no number | `SECURITY.md`; what is read from outside is data; the rule for the tags `v*`; the CI with a read-only token and its actions fixed by commit; the exposure, measured | T69, F132, T70, T71 |
| 2 · signed | [P] the first of: the author is about to announce Flow outside the circle of the testers; someone the author does not know stars, forks or opens an issue; more than 10 people clone it in 14 days | a release is followed only when the author's key signed it; signed commits on `main` | F130 |
| 3 · delayed | [P] the first of: more than 100 people clone it in 14 days; a second person can publish | a release waits some days before a machine follows it by itself | F131 |

## What it leaves open

- The numbers of levels 2 and 3 are guesses [P]: 10 is twice the circle of the testers of today.
- Whether the daily check of the update (`git ls-remote`) counts as a clone in the host's numbers is not known; T71
  finds out, since it would make every tester count once a day.
- A check before a prompt (F133) makes a release reach a machine within the hour instead of the day: a bad one
  spreads as fast. It is one more reason for level 2 to come before Flow is announced.
- The host keeps its numbers for 14 days: T71 writes them down at each release so that the history stays.
