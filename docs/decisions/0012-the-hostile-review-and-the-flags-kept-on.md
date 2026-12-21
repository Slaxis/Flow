# 0012: the hostile review, and the flags a project keeps on

Status: accepted · 2026-12-18 · built 2026-12-19 (F51, F53, F52)

## The author's words

- [D] "Quem escreve o código não é bom revisor dele: carrega as próprias premissas e lê o que quis
  escrever, não o que está escrito. Por isso, a implementação e a revisão são feitas por contextos
  diferentes."
- [D] "se for vitamina necessidade e valer a energia (token) é sempre. entraria na feature. eu acho que
  faz sentido um teste hostil por feature"
- [D] "o usuario pode ligar e desligar varios modos do flow dele e ter uma experiencia customizada [...]
  isso vale pro flow automatico, semi e manual"
- [D] "1 ok 2 sim 3 recomendado 4 sim 5 sim", to the five points below.

## What was decided

1. **Two reviewers, two questions.** `--verify` gets the plan and the diff and asks whether the plan was
   kept. `/hostile` gets only the files (3 at most) and one angle, and asks how to break them. Both stay.
2. **On by default, in every feature that changes code,** and it can be turned off. A feature of text or
   plan only has none.
3. **Who decides on what it finds.** In `manual`, it shows the findings and stops: the author decides. In
   `auto` and `semi`, a bug with a red test against something the project promises is fixed, one commit per
   bug with its test; the hypotheses and the design questions go to the hand test. A finding the author accepts counts as a correction (0013).
   A bug that was there before the feature (its test is red on the commit it started from) is never fixed inside
   it: it goes to the author as a suggestion [P] 2026-12-19, after the first review found 8 of them in `flow.py`.
   **Changed on 2026-12-20 (F75).** [D] "toda hora ter q ficar aprovando quais achados vão pro roadmap. se ta ligado em
   hostile é pra alimentar de achados, ponto. então o hostile entrega os itens e eles já são priorizados que nem oq os
   q eu mando na sequencia". In the three modes, and in `/hostile` alone: a bug of the feature is fixed before `dev`;
   the old bugs, and the hypotheses as one item, enter the plan by themselves and compete in the priority list. Nobody
   is asked. [P] The design questions are lines of the report: an opinion is no finding. The filter is the check of
   section 3 of `/hostile`: a red test, for the reason claimed, against something the project promises.
   **Changed on 2026-12-20 (F88).** [D] "a revisão hostil em todos os repos está toda hora encontrando os mesmos bugs
   [...] ja ignorar oq eu ja sei destruir"; "é o destruction list, os itens já foram colocados no roadmap mas se ainda
   não estão prontos, continuam la"; "2 muda". The agent also gets what is already known of the files it attacks: the
   open items of the plan the review found, as proven facts, one line each. The plan is the list: an item leaves it
   when it is fixed. Suspicions, the plan and the reason of the change stay out of the brief, as before. [P] The angle
   is one not spent on those files yet, also in the core, where `promise` came every time; and the design questions
   already asked are kept, so they are not asked again. The cost accepted: knowing what was found may lead the reading
   a little. The ledger counts what still comes back (`known`), to judge it by numbers.
4. **It comes before the merge into the integration branch:** the feature is committed and green on its own
   branch, and its bugs are fixed there.
5. **A project keeps flags on:** `/flow config --subagents --hostile` writes them; `/flow --hostile` and
   `/flow --no-hostile` hold for one call and write nothing.

| Flag | `auto` | `semi` | `manual` |
|---|---|---|---|
| `--subagents`, `--verify`, `--hostile` | can be kept on | can be kept on | can be kept on |
| `--dont-ask` | always so | no: it would take the author's yes away | can be kept on |
| `--act`, `--tracker` | typed each time | typed each time | typed each time |

6. **The effort** (F103) [D] 2026-12-20: "eu quero que a gnt tenha tb um /flow --effort low, medium, high. O low
   desliga todos os extras, hostile, verify, etc. o high liga tudo. o medium é o recomendado." `low` turns off
   `--hostile`, `--verify`, `--subagents`; `medium` is the default; `high` turns them on, with two hostile angles on
   every feature that changes code and Flow's agents at `effort: high`. A flag typed or kept wins over the effort;
   `--tips`, `--dont-ask` and every 🔒 stay out. [P] a flag typed is written whenever the effort speaks of it, so `--hostile`
   under `effort: low` is written.

## What it changes

- The contract, section 3: "a flag holds only for the invocation that carries it" gains the flags the
  project keeps on, which count as typed by the author (F26 and decision 0009 say the automatic Flow adds
  none by itself). Publishing stays as it was: never without `--act` or `--tracker`, typed.
- Whether the review is worth its tokens is being measured [P]: the ledger keeps how many bugs each one
  confirmed, so the default can be judged by numbers.
