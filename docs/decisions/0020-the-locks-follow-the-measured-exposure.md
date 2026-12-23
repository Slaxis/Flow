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

## The locks of the repo (T70)

What each one closes, and how it is checked. `python scripts/locks.py` asks GitHub, with no login, and says `on`,
`off` or `?` for the three it can see from outside.

| Lock | What it closes | Checked by | Whose step |
|---|---|---|---|
| two-factor on the author's account | a password alone publishes a release | nobody sees it from outside: [D] 2026-12-21, "3 sim" | the author |
| `main` takes no forced push and no deletion | the history a release stands on is rewritten | `locks.py` | done |
| a release tag `v*` is never moved or deleted | a tag already published is pointed at other code, under the same name | `locks.py` | done by the author, 2026-12-21: Settings, Rulesets, New ruleset, New tag ruleset; Enforcement status Active; target the pattern `v*`; Restrict updates and Restrict deletions; Create |
| a security problem is reported in private | a hole is told to everyone before it is closed | `locks.py` | done by the author, 2026-12-21: Settings, Advanced Security, Private vulnerability reporting, Enable |
| the token of the CI only reads, and the checkout keeps no credential | a run, or an action it uses, writes to the repo | a test of the suite | done |
| each action of the CI is fixed by the commit of its release | whoever keeps an action moves `v4` to other code | a test of the suite; to move one forward, the comment in `tests.yml` says how | done |
| the CI never runs a pull request with what is the repo's | a stranger's pull request reads a secret | a test of the suite | done |

Signed commits on `main` come with the key of level 2 (F130).

## How the exposure is measured (T71)

`python scripts/exposure.py --cloners <n> --visitors <n>`, run by the author when a release closes. It writes one
`kind: exposure` line in the ledger of this repo, since the host keeps the traffic for 14 days only, and says the level
that is on and what turned it on. What turns each one on is in `scripts/levels.json`; a test holds it to the table above.

- The stars, the forks and the issues of other people are public, and are asked with no login. The traffic asks for one:
  its two numbers are typed, from Insights, Traffic [D] 2026-12-21, `/f` on the plan. No token is kept on the machine.
- What only the author knows is said by a flag: `--stranger`, `--announce`, `--publisher`.
- A number that did not come is `?`, never 0.
- The daily check of the update should not show in the clones: GitHub's page says the graph counts "full clones (not
  fetches)". So the number says who installs, and nothing about who updated.
- The level is said here and not in the header of `flow.py`, which runs in everyone's projects [D] 2026-12-21, `/f`.

## What it leaves open

- The numbers of levels 2 and 3 are guesses [P]: 10 is twice the circle of the testers of today.
- A check before a prompt (F133) makes a release reach a machine within the hour instead of the day: a bad one
  spreads as fast. It is one more reason for level 2 to come before Flow is announced.
- The host's page does not say whether `git ls-remote` counts, nor how it tells one cloner from another. A robot or a
  CI that clones counts too: the number is a sign, not a proof.
