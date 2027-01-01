# 0025: when the doctor speaks is the project's choice

Status: accepted · 2026-12-25 · the question and the yes are the author's; the words, the numbers and what `off` ends are [P]

## The author's words

- [D] 2026-12-25 · "qual conta que precisamos fazer pra calcular os limiares de atuação e como o operador pode
  configurar os limiares pro seu gosto?"
- [D] 2026-12-25 · on what the process does with a remedy that is due: "o piloto pode insistir em ir pra direção
  errada, e o flow vai seguir alertando a urgência" (decision 0023), the sentence `off` is read by.
- [D] 2026-12-25 · `/f` to the plan of F168 and to its three recommendations, which are the rules below.

## What it replaces

The three limits of the doctor were one for every project: a warning from 1.0, time for the remedy from 2.0, urgent
from 3.0 (decision 0022), calibrated on one repo and twelve releases. A prototype that will not live long was told
as early as a library others depend on, and nobody could say otherwise.

## The decision

- **One word in `flow.json`:** `/flow config --remedy early|standard|late` keeps the three urgencies the levels start
  at. `early` is 0.5, 1.5 and 2.5; `standard` is 1, 2 and 3; `late` is 1.5, 2.5 and 3.5. A word the doctor does not
  know is refused by name, and nothing is written.
- **With no word, the effort says it** [P]: `low` is `late`, `medium` is `standard`, `high` is `early`. Who spends
  less is told later; who asks for more care is told earlier. A word kept wins over the effort.
- **`off` ends the question and the hold, never the alert** [P]. The process asks nothing before what is new, `auto`
  applies no remedy by itself, and urgent holds no close. The line of the alert stays in every header, read by the
  limits it had: those `off` was typed over, kept beside it (`"off": true`), else those of the effort. `/flow doctor`
  answers when called. The controller keeps saying what it sees; the pilot
  decides. It is the one place where decision 0023 ("at urgent a release closes only with the author's explicit
  yes, in every mode") gives way: the author's standing word, kept in the project, is that yes.
- **Numbers of the project's own are written by hand,** with no command: `"remedy": {"limits": [a, b, c],
  "horizon": n}`, each part optional. Three limits above zero, each above the one before; a horizon of zero or more
  (how many releases ahead the urgency looks: 2 when not said). What cannot be read is a 🔴 warning of the header,
  and the effort says it again. A word typed later takes the place of the numbers.
- **The doctor still knows nothing of the process:** `flow.py` turns the word, or the effort, into the limits and the
  horizon and gives them to `doctor.exam`. The screen prints them when they are not the standard, so each level is
  read by what gave it.
- **The net by its zone** (from the hostile review of F166). With the reach of the tests red, testing what exists
  comes first whatever level the limits give that measure, and its step is as due as the surgery it comes before.
  Left quiet by the limits, its target is to leave the red. Alone it asks nothing: there is no surgery.
- **A no at a warning speaks of no alert** (promised in the report of F167): under time for the remedy nothing in
  the process was asking, and the line that confirms the no says so. It answers none either: when the remedy comes
  due in the same release, by a new measure or by limits moved, the doctor asks. A yes at a warning took the remedy,
  and stays the answer.
- **The yes of `semi` says the stop it was given to** (from the hostile review of this feature): `flow.py --auto --go
  plan` or `--go remedy`. Moving when the doctor speaks between a plan and its yes could make a remedy due, and the
  yes to the plan applied it unseen, in the mode where it is asked first. The other kind is now shown, never run.
  `--go` alone is a yes to whatever comes first, as it was.

## What it costs

- A project at effort `high` hears the doctor earlier without having asked for it. In this repo, `early` would have
  said time for the remedy in each of the twelve releases measured.
- The words move the limits by half a point, on a count calibrated on one repo. They are a place to start, as the
  limits were.
- With `off`, a project in the red closes releases with one line of warning and nothing else. It is the author's
  word, and the line says it every time.
- Nothing goes back to "follow the effort" by a command: the member is taken out of `flow.json` by hand.

## Still open

- A word that goes back to following the effort.
- The limits by measure: today the three hold for all ten.
- Whether `early` and `late` are the right distance from `standard` needs the ledgers of more projects: a question
  for the research, written before it is measured.

## What moved

- `skills/flow/scripts/doctor.py`: the limits and the horizon are arguments; `by_hand` reads the numbers; the net by
  its zone, as old as the surgery behind it; the level of a kept answer is read. `skills/flow/scripts/flow.py`:
  `remedy_of`, `--config --remedy`, the row of the table, the warning, `--go plan|remedy`.
- The contract (sections 1, 3 and 8), `/flow`, `/release`, the README and the page of commands.
- The Vila: the app, at effort `high`, is read `early`; the library keeps `late`.
