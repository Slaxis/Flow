# 0024: the team of Flow

Status: accepted · 2026-12-25 · who decides the team, the ceiling and the speech button are the author's; the roles,
the three ready teams and the order of the steps are [P], approved by the author. F174 wrote the roles in the
contract (section 11, 0.20.18). T88 proved the ground (0.20.24). Not built yet: F175 to F184 and T89 build it, and until then Flow works as "What it replaces" says.

## The author's words

- [D] 2026-12-25 · "o deploy do flow num repo novo desdobra as skills. os parâmetros das skills que o repo pode mexer,
  modelo e effort. quando? quando eu vejo pelo gasto de energia que dá pra diminuir [...] ou quando o modelo não tá
  conseguindo resolver ou tá bugando muito."
- [D] 2026-12-25 · "o flow chega pro operador [...] ele entende o problema, recomenda um profissional sênior, ...,
  júnior pra cada função com uma carga, dado o que o operador descreveu. daí no processo de mensuração e controle, um
  remédio pode ser aumentar a senioridade ou a carga de um agente."
- [D] 2026-12-25 · "um repo que o flow atualize que nunca tenha calibrado o time, o flow tem que propor a calibração. o
  time deve ser calibrado na entrevista inicial e o operador tem que aprovar. o flow pode sugerir mas o operador
  aprova."
- [D] 2026-12-25 · "o operador pode ter um plano simples e mesmo a recomendação sendo uma senioridade, o operador pode
  querer botar um monte de júnior pra não gastar nada e resolver o resto. então no limite, o operador é o chefe, ele
  resolve a equipe, e o consumo de token é proporcional à decisão dele."
- [D] 2026-12-25 · "o flow como controlador pode dizer \"remédio: aumentar o effort do revisor hostil\" por exemplo.
  mas cabe ao operador alterar a equipe."
- [D] 2026-12-25 · "o modelo / effort do flow é o limite superior de todos os agentes. é tipo em governança pública que
  ninguém ganha o salário maior que o governador. daí o operador tem um botão que regula o máximo de geral, se ele
  quiser."
- [D] 2026-12-25 · "o botão de verbosidade [...] um dev veterano não quer explicações, quer só resposta curta e mínima
  com links. ele vê o resto. um novato de repente quer ver explicação em tudo, vê valor em aprender [...] isso vira um
  botão pra geral."
- [D] 2026-12-25 · "traduz isso pra uma régua lúdica que nem o da senioridade e pergunta pro operador."
- [D] 2026-12-25 · to the plan shown: "sigo contigo" (the team Flow suggests); "entendi, perfeito" (the names of the
  agents); "legal, tendo o análogo pro inglês" (the ruler of the speech); "ok" to the parameters in `flow.json`, to
  asking once in a project that never calibrated, to the tip off at the shortest level, and to four questions in the
  start.

## What it replaces

- Every agent Flow opens (the hostile review, the verifier, the builders of `--subagents`) is a general one, in the
  model of the session, briefed by a text written again in each call. `effort` (F103: low, medium, high) is the only
  knob, and it is one word for all of them.
- Two controls decide how much Flow says: `explain` (`plain` or `short`, set by "Do you program?") and `--tips`. The
  size of each report is fixed in its skill.
- The start asks three questions ([D] 2026-12-23, F136).

## The decision

1. **The operator is the chief.** They give the ideas, test by hand, publish, and decide the team. Flow is the
   controller: the main conversation and `flow.py`. It plans, integrates, measures and recommends, and it is the only
   one that writes the plan and the integration branch.
2. **Flow suggests, the operator approves.** The team is calibrated in the start, with the other answers, and holds
   only with the operator's yes. They may refuse the suggestion and put everyone in junior: what is spent follows
   their decision, and Flow does not block it. It measures the failure and keeps saying what it sees.
3. **Flow never changes the team, in any mode.** A remedy of the team ("raise the load of the hostile reviewer") is
   said by the doctor, with its reason, what it should cost and the command. In `auto` the work goes on with the team
   the operator approved: it is the one remedy `auto` does not apply. Decision 0023 holds as it is for the remedies of
   the canon.
   [D] 2026-12-28 · one exception, "sim": in `auto`, Flow may raise **one station, for one call**, to its setting of high,
   under a ceiling of energy the operator set (decision 0029). The team kept in the project still changes only by them.
4. **A project that never calibrated is asked once,** at the first `/flow` after the update. A "not now" leaves one
   line in `/flow config`. Until a yes, everything runs as before.
5. **The ceiling.** The model and the effort of the session of Flow are the upper limit of every auxiliary, and the
   operator may lower the ceiling of the auxiliaries below the session. No auxiliary runs above the controller.
6. **The roles,** and the name of the agent of each:

   | Role | Agent | What it does |
   |---|---|---|
   | 🔨 the builder | `flow-builder` | writes the code and the tests of a feature; an agent of its own only with `--subagents` |
   | 🥊 the hostile reviewer | `flow-hostile` | tries to break what was built, with no memory of the conversation |
   | ✅ the verifier | `flow-verifier` | reads the plan against the diff, read-only |
   | 🔬 the lab | `flow-lab` | runs the exam the doctor asks for: the review of `/canon`, the diagnosis of a remedy |
   | 🔭 the scout | `flow-scout` | reads in breadth, read-only, and says where to look |

7. **Three rulers,** each with its words in the project's language:

   | Ruler | What it is | English | Portuguese |
   |---|---|---|---|
   | seniority | the model | junior, mid, senior, principal | júnior, pleno, sênior, principal |
   | load | the effort | low, medium, high, xhigh, max | baixa, média, alta, extra, máxima |
   | speech | how much Flow says | 🎯 straight talk, 💬 chat, 🎓 lesson | 🎯 papo reto, 💬 conversa, 🎓 aula |

8. **The team Flow suggests** starts strong on purpose: spending too little costs a whole cycle, spending too much
   costs tokens. The builder at the ceiling; the hostile reviewer at the ceiling of the model, with a high load; the
   verifier and the lab at the ceiling of the model, with a medium load; the scout mid, with a low load. Two other
   ready teams stand beside it: the economical (everyone junior, low load, no reviewer and no verifier) and the
   careful (the reviewer with two angles and the load of the ceiling, the verifier on).
9. **The speech button.** One level per project, asked in the start and never deduced. Straight talk: the result,
   the numbers, the links and the next command, with no explanation, and the tip off unless `--tips`. Chat: the
   reports of today. Lesson: each stop says why it exists, each word is explained once, the tip always. It takes the
   place of `explain`. It cuts what reaches the operator, never what the agents hand to each other. No level cuts an
   alert, a question that waits for the operator, a deviation from the plan or what was not verified.
10. **The start asks four questions:** do you program, what is it, the team, the speech. "Do you program?" decides
    only the mode. It changes the three of F136.
11. **Where it is kept:** in the `flow.json` of the project, and passed in each call to an agent. Never in the memory
    of the agent, nor in a setting of the machine: another project is asked again and may answer differently.

## Why

From the sources read on 2026-12-25 (`research/data/2026-12-25-fontes-complexidade-fabrica-e-agentes.md`) and the
ledger of this repo:

- As the sources were read [P], an agent of its own pays in three cases: reviewing with no shared context, reading in parallel, and keeping
  volume out of the conversation of the controller. Cutting the work by specialty alone does not; so the builder
  stays one writer.
- In 31 measured batches the agents were 47% of the energy. The hostile review is the one role with a measured
  yield: 73 bugs of the feature and 43 older ones, in 14 reviewed batches.
- Nobody measured the effort of each node. The team Flow suggests is a starting point, and T88 and T89 measure
  before the doctor recommends anything.
- The theory already said it: Flow has the filter and has no policy. The mode, the effort and the leap are the
  operator's choice, and the rule is to recommend, not to switch.

## What it costs

- The install grows: the user's folder of agents, said in `SECURITY.md`.
- Four questions in the start, where there were three.
- A team that is too cheap is allowed. Flow says so and goes on.
- Little data per project: the estimates start from the default of Flow, and no recommendation rests on one batch.
- A model the operator does not have falls to the session's, with a line saying so.

## Still open

- Whether the recommendations hold, by the stored rounds of hostile review run again with two teams (T89).
- How `effort` (F103) and the ready teams fit [P]: the word names the ready team, and `team` keeps what the operator
  changed role by role. Settled in the plan of F176.
- Left for later: Flow as a plugin of Claude Code (it renames every command), a builder isolated per feature, teams
  of agents, an agent that opens agents beyond one layer, and an auxiliary stronger than the session, which the
  ceiling forbids.

## 2026-12-29: what was measured (T88)

`research/data/2026-12-29-agentes-com-nome.md`, one case of each, in Claude Code 2.1.358:

- A named agent runs in the model and the effort of its file; those of the call win, each by itself.
- With no effort named, an agent on the model of the session runs at the effort of the session; on another model, at `medium`
  whatever the session has. So every role that changes model names its load.
- Claude Code holds no ceiling: an agent may run above the session. Item 5 is held by `flow.py`.
- A skill and a script read the effort of the session (`CLAUDE_EFFORT`); neither reads its model from the environment.
- The record of a session keeps the model and the effort of each answer: the cost by role can be told (F179).
- An open session finds a new agent from its next message on, and only when the folder of agents existed when it opened.

## 2026-12-26: each role is a sector

- [D] "tudo que consideramos um 'único' agente (doctor, etc) na verdade é um setor, e o mínimo do setor são 3"; "se o
  sênior considerar o plano do júnior suficiente, aquele setor passa a ser júnior"; "toda vez que executar esse
  processo, a gente anda 1 unidade no eixo model / effort". Built by F190.
- [D] The order: the sectors first, with a release of their own; then the graph and the review of the layers: "melhor
  expandir primeiro, depois refinar".
- [D] The six answers of the author, the same day:
  1. The calibration proposes the step and the author approves it with a yes: item 3 holds.
  2. It runs only when the author asks for it or the doctor suggests it, never on every task.
  3. In a sector already at the ceiling, the judge runs at the ceiling too, without knowing whose plan is whose.
  4. It compares the plans when the role makes one, and the results when it does not (the hostile review: the bugs).
  5. One axis at a time, the model first with the same effort, then the effort: "tem q ter uma memória pra alternar".
     The sector remembers which axis it tried last, and the next calibration tries the other.
  6. The first sector is the hostile review, whose rounds are already stored.

## What moved

- T88, F174 to F184 and T89 entered the plan, in the packs P81 to P86, after F165 on the track.
- F140 (each role of `--cry` in a model of its own) now waits for F176: the team is where a role keeps its model.
- F150 (the canon in one line) now waits for F178: the speech button takes the place of `explain`.
