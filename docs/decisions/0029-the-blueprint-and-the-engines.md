# 0029: the blueprint, the engines and the oracle

Status: accepted as the direction, 2026-12-28 · the words are the author's; the shape is [P]. Nothing here is built yet: F206 to
F208, F138 and F205 build it.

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

## Still open, for the author

- Whether `auto` may raise a station by itself, under a ceiling of energy. Today Flow never changes the team (0024, item 3).
- Whether a disagreement between plans becomes a question to the operator.
- Whether the history of a repo travels in git. Today the ledger is local to the machine.
