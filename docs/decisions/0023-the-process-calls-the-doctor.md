# 0023: the process calls the doctor

Status: accepted · 2026-12-25 · the controller and what each mode does are the author's; where the step enters is [P]

## The author's words

- [D] 2026-12-25 · "o remédio é obrigatório quando o flow decidir. o flow é um controlador. ele tem que dizer pro
  usuário que chegou a hora de usar um remédio, tal qual um auxiliar de voo ajudaria o piloto. o piloto pode insistir
  em ir pra direção errada, e o flow vai seguir alertando a urgência".
- [D] 2026-12-25 · "em modo auto o remédio tem que ser aplicado, em modo semi e manual o remédio tem que ser
  aprovado".
- [D] 2026-12-25 · "o alerta do processo é \"chamar o doctor\". e aí a gente isola a lógica do processo do doctor".
- [D] 2026-12-25 · `/f` to the six recommendations of the plan of F167, which are the rules below.

## What it replaces

The control of F36 read the quadrant: one release in the debt (the author pleased while the score of the canon
fell) reserved a pack for a remedy in the next plan, and two in a row held the close for the author's yes. It
looked at the score, which hides a measure that gets worse while others get better (decision 0022), and it lived
in the text of two skills: no script said it, so an agent could forget it.

## The decision

- **The doctor says what is due, the process does the rest.** `doctor.due` gives the level, for how many releases,
  the first remedy of the treatment and the author's answer; `flow.py` turns it into an alert, a step and a hold.
  The doctor still knows nothing of the plan or of the modes.
- **The alert is one line of every header,** from time for the remedy (⚠️) up, while the author did not accept
  the remedy: `- ⚠️ time for the remedy · in alert for 3 releases: /flow doctor`. A warning (💊) stays on the
  doctor's screen.
- **The step enters before anything new starts,** never in the middle of what is underway: a correction being
  built, a release that waits for its test or its close, and what is in `dev` to compose all come first. Then
  `flow.py --next` names `/flow doctor`, before a new feature, a request of another project or an empty plan.
- **By mode:** `auto` applies the first remedy (`/flow doctor yes`: `/canon <remedy>`, whose items enter the plan);
  `semi` shows the screen and stops for the yes; `manual` names the step and the screen ends with the question.
- [P] 2026-12-27 (F189) **What Flow sends Claude to, Claude may call.** `/canon` was reserved to who types it, so the yes was kept
  and the remedy never ran. Now only `/f` is reserved: a yes is never guessed. Called alone, `/canon` may run its own
  script and write in `.flow/` without asking, and nothing else.
- **The answer is kept,** one `kind: remedy` line of the ledger for the last release measured, and asked once per
  release. A yes is silence until the next release is measured: only its measure says whether the remedy worked. A
  no ends the question and not the alert: the line stays in every header, saying it was refused, and the question
  comes back with the next release. The last word wins.
- **The items of a remedy that is due go to the head of the track,** before the author's next item.
- **At urgent (🛑) a release closes only with the author's explicit yes,** in every mode and with `--dont-ask`,
  whatever was answered to the remedy. It takes the place of the two releases in the debt.
- **A remedy that rests only on a value the last release did not take is applied by nobody:** in `auto` the step
  stops and asks. Nobody saw that measure since.
- **The quadrant is a portrait.** Its reserve and its brake leave, with `debt_streak`.

- [P] 2027-01-01 (F257) **The correction just asked for is underway,** from the moment the triage writes it, also when the release
  has more to build: it comes before the remedy, in the three modes, and the remedy right after it. The triage names its items in the line of the test.
- [P] 2027-01-01 (F257) **The yes is kept when the diagnosis is confirmed.** One the reading of the code does not confirm is kept as
  `unconfirmed`: nobody accepted it, no item enters, and the doctor asks again with the next release.

## What it costs

- A release whose score fell with every measure still quiet reserves nothing any more: the doctor names no remedy.
- The yes is kept when it is said, not when the items are built. Items cut in `/roadmap` leave the alert silent
  until the next release is measured.
- A project in alert carries one more line in every reply. It is the point.

## Still open

- The limits as the project's choice: decision 0025 (F168), which also lets a project turn the question and the hold off.
- The rise of a measure across releases that did not take it (F170).
