# 0027: the robust Flow

Status: accepted · 2026-12-27 · the words, the direction and the answers below are the author's; the map of actions and
the reward are [P]. T97 wrote both in the theory (0.20.6); F192 keeps the data (0.20.18).

## The author's words

- [D] 2026-12-27 · "o flow 0.20.0 (próximo release) se trata do robust flow. O robust flow é o flow com o canon theory
  aprovado pelo hostile research, com a teoria bem feita e pautada na literatura, e a aproximação prática conduzida como
  um experimento científico, nos meus repos locais. porque aí pelo menos eu sei que estou liberando pros meus amigos uma
  ferramenta que tá rodando \"certo\" pra mim."
- [D] 2026-12-27 · "o genérico é: ação (especializada). então nos dois fluxos do flow, a gente tem ações do operador e
  ações do flow. [...] o doctor e suas ações podem ser o setor \"remédios\", que é uma especialização das ações numa
  região específica do grafo."
- [D] 2026-12-27 · "estado, ação, recompensa. um framework de reforço, integrado ao fluxo de controle. e através do
  reforço a gente chega no controle ótimo do repo."

## The map of actions [P]

What the operator does: gives the wish, answers a plan, tests by hand, calibrates (the mode, the effort, the team, the
limits), publishes. No one does these for them, except the answer to a plan, which `auto` takes.

What Flow does, by sector. A sector is a region of the graph of calls; its workers are the roles of decision 0024:

| Sector | Its actions | Skills today | Who works there |
|---|---|---|---|
| Reception | collect, triage, unfold, put in order | `/roadmap`, `/test-notes` | Flow; the scout reads |
| Building | plan, build, test | `/feature`, `/leap` | the builder; the scout reads |
| Review | attack the code, attack a research, check the plan against the diff | `/hostile`, `--verify` | the hostile reviewer, the verifier |
| Remedies | measure, diagnose, treat (test, prune, simplify, modularize) | `/canon`, `/flow doctor` | the lab |
| Delivery | compose, open the PR, close, say what changed | `/release`, `/pr` | Flow |
| Command | estimate the state, choose the next action, recommend | `/flow`, `/checklist`, `flow.py` | Flow alone |

Remedies propose and Building builds, as today. Command is not a sector like the others: it is the policy, the one that
chooses among their actions.

## State, action, reward [P]

- **State:** the requirement, the code and the tests by their measures, the satisfaction, the quality of the
  instructions, the piles of the plan. Most of it is in the ledger; the intention of the operator is never seen, only
  estimated.
- **Action:** one of the map, with its knobs (effort, team, size of the leap).
- **Reward:** what the state came closer to the healthy region, less the energy spent. It arrives late: the satisfaction
  comes at the hand test of a release, and has to be shared among the batches before it.
- **What stands in the way of the optimum:** 35 batches with energy measured, one operator, one repo; a reward made of the
  same measures the actions move invites winning the number; trying a worse action on purpose costs the operator a cycle.
- **The order:** first keep each turn as state, action and reward (F192); then recommend by rules, as the doctor does;
  then, in the experiment (T96), compare what was recommended with what was chosen; and only then learn, starting with
  the small choices that repeat often. "The best policy seen so far" is what can be claimed; the optimum is the direction.

## The answers of the author, 2026-12-27

1. [D] 0.19.1 closes with what is in `dev`, so that the next release is 0.20.0.
2. The release, in order [P]: F186, F189, T95, T97, F192, T42, T98, T96. The experiment is the last, so that nothing
   else of Flow moves while it is measured. The sectors that calibrate themselves (F190) go to the release after, which
   changes the order of 0024.
3. [D] "boa": it closes when three repos of the author close a release each, with no correction of Flow itself.
4. [D] "é nosso documento de trabalho, fica só entre nós nesse sentido, não é o documento 'final' pro público":
   `research/canon-theory.md` stays in the public repo, and no page of the public links to it (T98).
5. [D] T40 and T41 leave the plan: the theory as the README and the formulas inside the simple page are the opposite of
   three separate pages.
6. [D] 2026-12-28 · "INICIANTE, AVANÇADO, PESQUISADOR": the public pages are split by reader, no longer by format. The first
   two are about using Flow, by its commands; the mathematics, the control and the agentic engineering are only in the third
   (T42, T98, T100). Until they are built, `docs/STYLE.md` says the pages of today.

## The theory written again, 2026-12-28

The author approved the 22 equations, the three diagrams and these four answers before any text was written:

1. [D] The goal is to enter the healthy region with the least energy: S̄ ≥ 0.5 and no remedy due. It was "until
   S ≥ s*", and s* never had a number.
2. [D] Inside that region the reward stops growing, so that Flow does not spend energy after the last points of the score.
   The form of the reward is still [P].
3. [D] The price of the energy in the reward (λ) is not chosen before the experiment (T96): until then satisfaction and
   energy are kept apart.
4. [D] A hand test with no approval, expansion or correction takes no place among the last three of S̄. Built by F203
   (0.20.7).

**Settled,** found by the hostile review of the new text: neither the goal nor the reward asked for what the operator
asked. In a project already in the region, with features waiting, building nothing would be the best choice. Flow does not
do that, because its rules build what is in the plan; the equation needed a term for it.
[D] 2026-12-28 · "perfeito", to the goal: deliver what is in the release, end in the healthy region, and spend the least. The
form in the reward, the share of the release that was approved, is [P].

## The next public release, 2026-12-28

- [D] "eu diria que o próximo release público é o \"flow subagêntico robusto\". ou seja, as fórmulas de controle e reforço com um
  mvp implementado completo usando subagentes onde fizer mais sentido, como metaheurística."
- [P] What that asks of the plan, in order: the agents with a name and the team (T88, F174, F175, F176); the tests written by
  who never sees the code (F138); each turn kept as state, action and reward, with the cost of each role (F192, F179); three
  translators at the high effort (F205); the drawings with the specialists (T99). It amends 0024, where the builder stays one
  writer: the code still has one, and the tests leave its hands.
- [D] 2026-12-28 · "ok": what waits in `dev`, with F203 and F135, is composed and tested first, as a release of its own; the
  subagentic one comes next and is the one that goes public.
