# 0029: the blueprint, the engines and the oracle

Status: accepted as the direction, 2026-12-28 · the words are the author's; the shape is [P]. F206 built the
blueprint as data (`skills/flow/engines.json`, 0.20.18), with what already ran: `--high` raises `attack` and `check`, and
refuses the others by name. F207, F208, F138 and F205 build the rest.

## The author's words

- [D] 2026-12-28 · "o flow é uma máquina. tem o motor v4, o motor v8, motor v16. todos 3 são motores, então eles têm um blueprint
  comum. só que cada um é um motor diferente [...] eventualmente todos implementam um subcaso da matemática do high"; "mesmo na
  máquina 'low' eu posso usar um parâmetro só pra executar um passo em high e ligar atomicamente o modelo de especialistas".
- [D] 2026-12-28 · "isso é teoria de ensemble pura. ensemble em paralelo com um agregador com uma função de 'voting' ou
  'selecting'".
- [D] 2026-12-28 · "quando o comando delegar pra algum agente, ele pela tarefa dimensiona o agente, projeta o tempo e energia, e
  depois verifica"; "toda vez que eu ligo o espírito da máquina, ele tem que ter todas as ferramentas pra conseguir ser o
  'oráculo' do repo, baseado no histórico".

## The blueprint [P]

Five stations, always in this order: plan, tests, code, attack, check. Each is the same piece, with four settings:

| Setting | What it says |
|---|---|
| how many | the specialists of the station; 0 is off |
| context | what they may see |
| angle | what makes each one different from the others |
| join | add up, choose one, or vote |

| Station | low | medium | high | Joins by |
|---|:-:|:-:|:-:|---|
| plan | 1 | 1 | 3 | choosing |
| tests | 1, in the conversation of the code | 1, never sees the code | 3, never see the code | adding up |
| code | 1 | 1 | 1, builds the plan chosen | choosing |
| attack | 0 | 1 | 2 | adding up |
| check | 0 | 0 | 1 | voting |

- With one specialist the join does nothing, and with none the station passes on what it got: the three engines are one formula
  with different numbers. A bigger engine is not a better result by that alone: it depends on who joins, and is measured.
- `--high <station>` runs one station with its whole setting of high, in that call only.
- A station with more than one returns its result **and how much they disagreed**: a sign that the request is ambiguous.
- The chassis is the same in every engine: one writer of the plan and of the integration branch, a red test stops, every batch
  goes to the ledger, the hand test and publishing are a person's.

## The oracle [P]

Before delegating, Flow writes what it expects; after, what happened. A new session reads the facts, never a summary someone
wrote, and works out the numbers again.

## The answers of the author, 2026-12-28

1. [D] "acho que tem que ficar local, por enquanto. o operador gasta hd mas não git": the history of a repo stays on the
   machine, out of git. A clone starts from the default of Flow.
2. [D] "sim": in `auto`, Flow may raise one station to high by itself, for one call, up to a ceiling of energy the operator
   set. In `semi` and `manual` it suggests. With no ceiling set, it only suggests [P].
3. [D] "gera um cadeado e aí precisa de revisão": plans that disagree raise a 🔒. The work stops there in every mode, `auto` too,
   until the operator has seen the plans and chosen. How much disagreement raises it is a number to set when F205 is built.
