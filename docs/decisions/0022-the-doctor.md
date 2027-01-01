# 0022: the doctor: Flow says when it is time for a remedy

Status: accepted · 2026-12-25 · the controller, the doctor and its isolation are the author's; the count is [P]

## The author's words

- [D] 2026-12-25 · reading the contract: "está faltando no fluxo atual uma etapa, que é no desdobra, depois do
  release, que é a mensuração e a aplicação dos remédios. isso tem que ser formal no flow" (F164).
- [D] 2026-12-25 · "o remédio é obrigatório quando o flow decidir. o flow é um controlador. ele tem que dizer pro
  usuário que chegou a hora de usar um remédio, tal qual um auxiliar de voo ajudaria o piloto. o piloto pode insistir
  em ir pra direção errada, e o flow vai seguir alertando a urgência"; "em modo auto o remédio tem que ser aplicado,
  em modo semi e manual o remédio tem que ser aprovado" (F167); "como o operador pode configurar os limiares pro seu
  gosto?" (F168).
- [D] 2026-12-25 · on the table of the urgency of each release: "essa tabela que tu acabou de inventar é o /flow
  --doctor. [...] o flow doctor mostra essa história (dossiê médico) e o melhor tratamento (sequência mínima de
  remédios). daí o alerta do processo é \"chamar o doctor\". e aí a gente isola a lógica do processo do doctor".

## What it replaces

The remedy of F42 and F43 ran on one rule: among the measures 🔴, or 🟡 and worse than the release before, the one
that pulls the score most. Replayed over the twelve measured releases of this repo, it missed twice:

- the excess of complexity went from 62% to 84% of the way to red over six releases while the score of the canon
  stayed between 80% and 82%, because other measures got better; nothing asked for the remedy with any weight;
- at the release where it stopped getting worse, still at 84% of the way, the rule said "no remedy".

## The decision

- **The doctor** (`skills/flow/scripts/doctor.py`, `flow.py --doctor`, `/flow doctor`) reads the canon the ledger
  keeps of each release and says four things: the verdict, the dossier of each measure, the episodes of alert, and
  the treatment. The process asks it only for its level; it knows nothing of the plan, the modes or the steps.
- **The urgency of a measure** [P] is its solidity (1 to 5) times the distance from green (0 at green, 1 at red) it
  would have two releases ahead if it kept getting worse as in the last one: `w × min(1, d + 2 × rise)`. Two
  releases: one to apply a remedy, one to confirm it.
- **Three levels** [P]: a warning from 1.0, time for the remedy from 2.0, urgent from 3.0. Calibrated on one repo
  and twelve releases: a place to start, that F168 opens to each project (decision 0025: these are `standard`).
- **A level only goes down when the measure gets better.** One that only stopped getting worse is still where it
  was: the alert does not blink. One exception, found by the hostile review: a measure warned only for rising,
  quiet where it stands, was told to stop getting worse, and when it stops the warning ends.
- **The treatment** is the smallest sequence: the measures in alert grouped by the remedy that treats them (four
  remedies for ten measures), the most urgent first, one remedy per release. Testing what exists comes before any
  other when the reach of the tests is red.
- **The target of a measure** [P] is the first value, as it is printed, at which it is quiet with nothing getting
  worse: brought there, it has left the warning. The edge of the warning is still inside it.
- **A measure the last release did not take** keeps its level and its remedy by its last value, and the screen
  says which release that value is of: nobody saw it get better.
- `flow.py --remedy` leaves; what it said is the first row of the treatment.

## Still open

- What the process does at each level, by mode, and the rule of the two releases in the debt (F36): decision 0023.
- The limits as the project's choice: decision 0025 (F168).
- The count that compares what a remedy costs with what the debt adds to each next feature needs the ledgers of more
  projects: a question for the research, written before it is measured.
