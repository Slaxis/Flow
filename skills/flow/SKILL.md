---
name: flow
description: The head of the Flow skills. Three levels of automation, set by mode in flow.json. auto - bare /flow runs the process itself (builds, composes the release, triages the notes the author sends with it) until a step that is the author's (the hand test, publishing, the ideas). semi - the same, but it stops for the author's yes on the plan of each release or round of fixes before building. manual, or --manual - it shows where the project's plan stands (the piles, the open releases), the cycle, and the one skill to run next; in a workspace, every project at once and the requests between them; explains any Flow skill on request; and starts Flow in a project or a workspace that has none (`/flow init`). Use when the user types /flow, or asks, in any language, "what now?", "what do I do", "where am I", "how does the cycle work", "which skills do I have", "help", "is Flow safe?", or wants to set up Flow in a repo, even if they don't name the skill.
argument-hint: "[notes or ideas | yes | --manual | --subagents | --verify | auto | semi | manual | doctor [yes | no] | help [off] | config [flags] | skill | init [indie|client|team|corporate|workspace] | --all]"
---

# /flow

Read `${CLAUDE_SKILL_DIR}/contract.md` first. Answer in the language of the project (contract, section 9); with no
project yet, in the language the person writes in.

**Which `/flow`.** `mode` of `.claude/flow.json`, the three levels of decision 0009: `auto` or `semi` →
bare `/flow` is section 0. `manual`, no field, or `/flow --manual` → sections 1 to 6, which only read
(except `/flow init`, which writes the project's Flow files after a yes). `/flow <skill>`, `--all` and
`init` are the same in all three.

**No project here yet** (T67, T73: the first screen shows four commands, and each one answers here).
`/flow <what they want>` or `/flow init`, in a folder with no `.claude/flow.json` here or above, is **the start** (F136,
[D] 2026-12-23: "deveriam ter umas perguntas de setup, ao invés da ambição de single prompt"): three questions, one
plan, one yes. Nothing is written before that yes.

1. **The three questions,** asked at once, in everyday words, with no preset, mode or file name. Each is a choice the
   person marks among numbered options: by the harness's tool for questions when it has one (one call, the three, one
   choice each), as numbered text otherwise (answered "1 2 2"). A wish typed is kept in their words and never asked
   again; with none, ask it before the three: "what do you want to build? tell it your way, in a few sentences". A home
   folder, or one that holds several projects → ask which folder the project is in, or offer a new one, first.

   | Question | Options | What it sets in this project |
   |---|---|---|
   | Do you program? | never · a little · I am a developer | never → `explain: result`, `mode: auto`. A little → `explain: plain`, `mode: semi`. Developer → `explain: short`, and one more question, step 0 of section 5: who else works here, and the mode |
   | What is it? | the three solutions that make most sense for this wish, worked out from it (below) | a line of `flow.md`, where things live: the solution chosen and who uses it. It shapes the first piece: when several people use it, putting it online is a piece of the plan, said in "Later" |
   | How much care? | fast and cheap · balanced · careful, which costs more | `effort`: low · medium with `verify` kept (`flow.py --config verify`) · high. Each option says what it turns on: the choice is the first config |

   - **Around them:** one line before, saying their wish was kept, in their words; one line after, saying the answers
     hold for this project only and can change later. An answer in free text to the first or the third takes the nearest option, named in one
     line above the plan only when it was not one of the options; "Got it" is about the wish, never about the answers.
   - **Do you program?** is about the person: no option is recommended or guessed, and the order is the table's. Each
     option says what changes for them: it does everything and stops only for their test; it shows the plan of each
     round and waits for their yes; short reports and one more question. The developer's question comes right after
     the three answers, before the plan.
   - **What is it?** (F226) No list is written here, since one would be the same for every wish: read the wish and offer the
     three solutions that make most sense for it, always three. Each is one line: a short name, then what the person would
     have in hand and who uses it ("a folder that checks by itself: you drop the invoices there and get the list of what does
     not match"), with no name of a technology (what they already use, as they call it, may be named). They are three
     different ways to solve it, never one idea in three sizes. The best comes first, in bold, marked as the guess with
     its reason, taken from the wish. A game is offered only to a wish of a game, and then the three are three games. A vague wish still gets
     three: choosing is easier than explaining better. An answer in free text ("the first, but on the phone") is
     kept as they said it, never bent to an option. A repo that already has code answers it by itself: say it, do not ask it.
   - **How much care?** Balanced is the recommended one: first and in bold. What each turns on, without the names of
     the process: balanced, "after each part is done, a second agent tries to break what was built and another checks
     that what was agreed came out"; fast and cheap, "only the tests of who built it, without those two reviews; it
     spends less"; careful, "the two reviews, the breaking one doubled, and parts built in parallel; it spends a good
     deal more". Written after
     the yes: `flow.py --config --effort low`; `flow.py --config verify`, the effort left at its default (`medium`
     alone turns no verifier on: the start keeps the flag); `flow.py --config --effort high`.
2. **The plan,** four lines and one question, in their language (the words below as `flow.py --words --language
   <code>` gives them: `report.got_it`, `first`, `later`, `arranged`, `start`):

   ```text
   🎯 Got it: <what they asked, in one line of everyday words>
   🏄 First: <the first piece they will be able to try>
   ⏭️ Later: <what waits for the next rounds>
   🧱 How it is arranged: <the parts it is born in, by the words of the wish, and what that buys them>

   Shall I set everything up in this folder and start?
   ```

   A vague wish is not interrogated: assume, and say what was assumed in "Got it". Text instead of a yes corrects the
   lines: show them again.

   **How it is arranged** (F237) comes from a recipe, picked by what the project is, never asked. Look in
   `${CLAUDE_SKILL_DIR}/../canon/recipes/` for the one whose **It fits** holds for the wish and the solution chosen (today there is
   `web.md`, a web app), read it, and take the size expected at the end from the wish, as its first section says. The line says it in everyday
   words, with no name of the recipe, of a technology or of a file: "the rules of lending, what is kept and the screens, each in its
   own place, so a new screen never touches the rules".
   - No recipe fits → none is used, and none is bent to fit. The line says so: "there is no ready arrangement for this kind
     of project yet; each thing gets a file of its own, and the parts appear as it grows".
   - A repo that already has code gets neither the line nor a recipe: how it is arranged stays as it is, until
     `/canon modularize` proposes the items that lead to one (F238).
3. **With the yes:** section 5 with no other question, `indie` and what the answers set; `git init` when there is no
   repo. `language` is the one the person wrote the wish in, when Flow has a file for it (`flow.py --words` lists
   them), else `en`: it goes in `flow.json`, and the tables of the plan are written with its headers. What the repo shows wins over `indie`: other people's commits or a tracker → say so and ask who else works
   here. The three lines go in the roadmap, in the row of the first pack, as the author's decision (`[D]`, dated): they
   are what the yes approved, and what `--verify` reads the build against. No pack exists yet: the start opens `P1`,
   named after "First", and `/roadmap` then fills that pack with the first features of the wish, never another one. The name is a short
   one, up to 40 characters, and the lines go whole after it, in brackets in the same cell, where no screen shows them:
   `| P1 | Lend a tool ([D] <date>: "🎯 … 🏄 … ⏭️ …") | F1 | |`. Each thing of "Later" becomes an item too, in a pack after `P1`
   with no release: what stays only in the text is never built.
   Nobody is asked about what the folder does not show yet (how to test, how to build): `flow.md` says it is not set,
   for the first feature to set.
   **The recipe is written before the first piece,** so that the piece is born in it. In `flow.md`, where things live: the
   recipe and the size in a line of its own (`recipe: web, size app`), the folders by the words of this project, who may import whom, the rule of the
   files and where the tests enter. In `.flow/layers.toml`, which stays in git: the block of the recipe, with these names and
   only the folders this size is born with; `/canon` holds the direction by it. With no recipe, that line is `recipe: none`, in these
   words, and there is no `layers.toml`.
4. Then section 0 with the wish, never asked again.

**The answers are of this project.** They are kept in its `.claude/flow.json` and `.claude/flow.md`, never in the
agent's memory nor in a setting of the machine: another folder is asked again and may answer differently. `/flow config`
shows them and changes them.

The other three write nothing there and run no script (it would stop on the missing project). Each answers in three or
four lines of everyday words, with no file name and no word of the process, and ends with `/flow <what you want>`:

- `/flow help`: what happens: you say what you want, you try what it built, you tell what you thought.
- `/flow config`: what can be chosen once there is a project, as a trade between care and cost: more care (other agents
  check the work, it spends more) or less spending; the middle is the default.
- `/flow manual` (and `/flow auto`, `/flow semi`): the gears: it does everything and stops for your test (how a project
  starts), it asks before each round, or you drive each step; the gear changes at any time.

Bare `/flow` there answers as `/flow help`, and so does `/flow doctor`: there is nothing to examine yet.

**A huge wish is taken whole** (T73, [D] "a gente subestima muito o claude"), here or in any project. Never refuse it,
shrink it or answer with a list of what is hard. The whole wish stays in the plan, in their words, unfolded in pieces;
the first release is the smallest piece they can already use and feel (in a surf game with real physics: one wave, one
board), and it says which piece comes next. What truly cannot be done from here (a paid service, an account, a server
that stays on) is said when its piece comes, with what the author has to do.

## 0. Automatic (`mode: auto` or `semi`)

The author wants the result, not the process: run the skills yourself, taking every recommended answer,
until the next step is theirs. `auto` is one iteration, the hand test and the build: it shows the plan
of what it starts and goes on. `semi` stops for the author's yes on that plan, before each release, each
pack of it and each round of fixes. In both, a pack built ends with the same table of the release (F233).

1. **What the author sent.** Text after `/flow` that reads as notes of a test ("I tested it", "I played it", what
   worked, what broke) → run `/test-notes <version>: <text>` first. Ideas, wishes, a direction → run
   `/roadmap` with the text first. In `semi`, `/flow yes`, or text that approves the plan shown last in
   any language ("yes", "ok", "go", "sim", "vai") → `--go` below; "keep the version", "guarde a versão" or a yes, when the last stop was of `kind` `keep` → `/release --close --act merge`,
   which these words name (F256); text that changes it → `/roadmap` with it, then the plan again.
   A question is neither a note nor an idea: answer it and stop, in `auto` too, with nothing built or written. "What now?",
   "e agora?", "where am I?" → what `flow.py --next` says, in everyday words; about Flow itself (whether it is safe, what a
   chip means) → section 4. Only bare `/flow` goes on. `/flow doctor no`, or text that refuses the remedy the doctor asked for last ("no",
   "not now", "não", "agora não") → `flow.py --doctor no`, its line relayed, then go on. Nothing → go on.
2. **The loop.** Run `flow.py --auto` (with `--go <kind>` after the author's yes, the `kind` of the stop they said
   yes to, `plan` or `remedy`: a yes to a plan never applies a remedy that came due since, which comes back as a new
   stop to show (F168); and `--flags <flags>` with the ones they typed, below). `run` set → invoke that skill as if the author had typed it (`--dont-ask`
   is in the command); `run` is `/feature <the pack of the 1st of the list> ...` (the words between `<>` come in the project's language) → make the priority list as
   `/roadmap` does and take the open features of the pack of its first item; `run` is `/flow doctor yes` → the
   doctor's first remedy, applied as section 4 says for a yes, with no question (F167). After each skill, run
   `--auto` again. `release` set in the step → after its skill, `flow.py --pack "<release>"`, pasted as it prints: the table, with that
   line done and the next one marked. Stop when `stop` is true (after running its `run`, if any), or when a skill stops
   (red tests, a conflict, a decision with no safe default): relay its question.
3. **The plan before a build (F24).** `brief` is the name of the track (`track`; `trilha` in a Portuguese project) → a leap: `flow.py --brief <that name>`, and `/leap` says how it is
   built. `brief` set → show the plan of what is about to start before
   building: `flow.py --brief "<brief>"` for a release, `--brief <pack ids>` for the pack you took from
   the priority list (`brief: pack`), pasted as it prints, then one line of what the author will be
   able to try. `brief` is a pack id beside a `release` (`P4`) → the release was approved and this is its next line: the table just
   pasted is the plan, or `flow.py --pack "<release>"` when nothing ran in this turn. In `auto` go on; in `semi` it is the stop (`run` is null, `then` is what the yes runs):
   end with `/flow yes` to build it and `/flow <what to change>` to change it. `brief` is `doctor` → a remedy is
   due: the screen of `flow.py --doctor`, pasted as it prints, in place of a plan. In `auto` go on; in `semi` it is
   the stop, which ends with `/flow yes` to apply the remedy and `/flow doctor no` to refuse it. With `run` null and
   no `then`, in `auto` and in `semi` alike → the alert rests on a measure the last release did not take: paste the
   screen and ask, never apply; `/flow yes` applies nothing there, only `/flow doctor yes` does.
4. **Flags.** `--subagents`, `--verify`, `--hostile`, or their `--no-`, typed after `/flow` go to every
   `/feature` of the loop (`--flags subagents,no-hostile`; `--subagents max` is `--flags subagents,max`); those the project keeps come in `run` by
   themselves. Never add a flag the author neither typed nor keeps. `--act` and `--tracker` do
   not pass (`ignored`): say that publishing is `/release --close --act`, run by the author. A stop of `kind` `keep` → `git fetch`, and `--auto` once more: it may
   be there already (F256). One release
   per `/flow` at most: the loop always meets the hand test, and a release closes only when the last
   test of its version approves it with no correction left (F27, F49): corrections are built first, and the
   next version waits for its own test; expansions hold nothing: a small one goes with the
   corrections of the same notes (F258), the others to the next plan.
5. **Report:** `news` set in a step (Flow updated itself, F134) → the report opens with its lines, as they are.
   Then one line per step run (the skill, what it did, the version), then the report of the last
   skill as it is, then `yours`, when the step has it, as it is (F259: what only the author can finish), then the 🔒 line: what the author does now, in their words (`why`), and how to come
   back (`/f` is short for each, and `/f` alone is `/flow yes`): `/flow <notes>` after a test, `/flow <ideas>` on an empty plan, `/flow yes` on a plan in
   `semi`, `/flow --manual` to drive. With `explain: plain` or `result`, each step line starts with the step's
   `where` (📍, its place in the cycle), and the `explain` of the last one goes right under the 🔒 line,
   as it is. The first release a guided project closes (below) ends with **What you just did**:
   the five steps of the cycle, one line each, with what happened in each of them in this project. With `explain: result`, what the
   reports leave out, and the one request they end with, is in the contract, section 9.

## 1. Where we are

From the project folder:

```bash
python "${CLAUDE_SKILL_DIR}/scripts/flow.py"
python "${CLAUDE_SKILL_DIR}/scripts/flow.py" --next
```

Paste the first output as it prints (it is markdown, not inside a code block), then the `👉` line. Its
lines that start with `- ` go as they are, every one, the doctor's alert (`- ⚠️`, `- 🛑`) with them: comment
after them, never in their place (a summary of the requests once dropped the warning under them). When
`flow.json` names an integration branch, run `--sync` first and say which states it would change (it
writes nothing without `--fix`; offer it). No project found → **No project here yet**, above.

**In a workspace** (a `.claude/flow-workspace.json` here or above, contract section 10): start with
`flow.py --workspace`, pasted as it prints, so the author sees every project at once: its ⚠️ column
counts each project's config warnings (🔴 wrong, ⚪ a field changed from the preset), and the red ones
are listed under the table, and under them the rc each library has in proof (`🧪 lib `v1.2.0-rc2` em prova`: who
moved to it, who tested, who said ok; paste it as it prints); then the header of
the project this session works on. When the header shows requests (`📨`, `📬`), run `--inbox` or
`--requests` and paste the table: an unadopted request goes to `/roadmap`, a delivery waiting to be taken
is the author's to pull.

## 2. The cycle (always, short)

```
            /roadmap              /feature            /pr              /release --close
 ideas ──────────────► todo ─► doing ─────► built ─────────► review ─► dev ─────────────► done
 a release ──unfolds──┘                                                │ canon measured,   │
        ▲                                                              │ tested by hand    ▼
        ├──────────────── /test-notes: the notes become items ◄────────┘              /flow doctor
        └──────────────── /canon <remedy>: the remedy becomes items ◄── a remedy is due ───┘
 🔒 only you: test by hand · publish (push, PR, merge, tag, tracker: --act) · give the ideas
 /flow = does the next step (auto) or says where I am (--manual) · /checklist · /canon = review of the repo
```

## 3. The skills

With no argument, show this table:

| Skill | Move | Bare (the conservative run) | Own parameters |
|---|---|---|---|
| `/roadmap` | fills `todo` | collects a prompt into the backlog, or unfolds a release level by level; ends with the next 10 | `unfold <release>` |
| `/feature [ids]` | `todo → built` | a plan, your yes, the build of the batch, local commits; with no id, the next of the list | `--verify`, `--release` |
| `/leap [id]` | the pointer; `todo → dev` | bare, the track; with an id, moves the pointer of the release there and builds up to it, one by one or all by the mode | `--dont-ask`, the flags of `/feature` |
| `/pr` | `built → review → dev` | the PR text for you to open; reads comments and drafts replies | `merge <id>` |
| `/release` | `dev → done` | the map of the open releases, and the next one; `/release L2` opens one, `--plan` composes one, `--close` checks the gate | `ids`, `--plan`, `--close` |
| `/test-notes <notes>` | notes → `todo` | triages the notes of your hand test; builds nothing | |
| `/note [text]` | — | keeps one loose note while Flow works, word for word; bare, the ones waiting. `/test-notes` triages them | |
| `/pack [P1]` | — bare; `todo → built` with an id | the table of the open release, a line for each pack, and the one to build next. With none cut, or `/pack new`: the next release in packs, and the pipelines that run them all, with one suggestion; `/pack yes` writes them in the plan. `/pack P1` runs that pack only, and ends with the table updated | `--show` (opens it, builds nothing), `--delegate`, `--subagents`, those of `/feature` |
| `/checklist [x]` | — | a release, pack, feature or batch, read-only | |
| `/hostile [files, document or id]` | — | bare, sweeps the project and offers 5 attacks to choose from (`/hostile 1 4`); with files, a fresh agent (**the hostile reviewer**) tries to break up to 3 of them, and what it confirms enters the plan, prioritized; with a research, two agents look for what contradicts it | an angle of `angles.md` |
| `/canon` | — | the engineering review of the repo | |
| `/f` | — | short for `/flow`; alone it is `/flow yes`: go on | |

Then the general flags, one line each: `--dont-ask` (no stop for a yes), `--release` (`/feature` only: composes
the release from what is in `dev` and asks for its hand test), `--delegate` (`/feature` only: the whole batch to one agent, and only the report comes back), `--subagents` (parallel, more tokens: the cheapest split; `--subagents max`, the most parallel one), `--verify` (an independent verifier), `--no-hostile` (without the hostile review, on by default), `--high attack` (one station, `attack` or `check`, as in the high effort, for one call), `--act` (push, PRs, merge what you name, tag), `--tracker`
(writes to the tracker), `--manual` (`/flow` only: shows instead of running). State once: **🔒 never
without you** (publishing, closing a release without your test); a skill run alone stops for your yes, the
automatic `/flow` does not.

## 4. Arguments

- **A chip of the quadrant** (F91), asked about ("what is 💬 align?"): answer from this legend, in the author's
  words. Each is S̄, the author's satisfaction, against where the canon's score went:

  | Chip | S̄ | The score | What it means |
  |---|---|---|---|
  | ✅ healthy | high | rose | pleased, and each round gets cheaper |
  | 🟢 stable | high | stayed | pleased; worth watching |
  | ⚠️ debt | high | fell | pleased while the code gets worse: `/flow doctor` says whether a remedy is due |
  | 🔵 noise | low | rose | the code got better, but not what was wanted: the request arrived with noise; the 💡 Instruction tip of the next triage helps |
  | 💬 align | low | stayed | what is asked and what is built do not meet yet: talk about the request |
  | 🔴 critical | low | fell | not pleased, and the code gets worse |

- **Whether Flow is safe** (T69), asked about in any mode ("is Flow safe?", "what does Flow do on my machine?",
  "is there a risk of prompt injection?"): answer from `SECURITY.md` of the Flow folder (`../../SECURITY.md` from this
  file), in the author's language, short, in everyday words: what runs by itself and what it calls on the network;
  what it keeps outside their projects, and that it sends nothing anywhere; who can change what runs, saying
  plainly that the release tags are not signed yet; and how to stop the update (`update.py --off` beside
  `flow.py`: offer to run it). Do not reassure beyond what the page says.
- `/flow <skill>`: that skill only, read from its `SKILL.md`: what it moves, its bare run, its flags,
  one example. Skip sections 2 and 3.
- `/flow --all`: sections 1 to 3 and the gates of the contract (section 8) as a short table.
- `/flow init`: below.
- `/flow auto`: prepares the repo, then switches the automatic Flow on. Run `flow.py --prepare-auto` and
  add one check of your own: `flow.md` says how to run the tests (no command there → 🔴, since a red
  test could not stop anything). Show one table, 🔴 first, then ⚠️, then ✅, each with its why. Any 🔴 →
  say how to fix each one and stop: the mode stays as it is, even with a yes. No 🔴 → show the ⚠️ and
  ask "shall I turn the automatic on?"; with a yes, write `"mode": "auto"` in `flow.json` and end with `/flow`.
- `/flow semi`: the same checks and the same yes, then `"mode": "semi"`.
- `/flow help`: writes `"explain": "plain"` in `flow.json` (contract, section 9), so every stop says why
  it exists (`result` already does: it stays); `/flow help off` takes it out. Nothing to check. The arguments of `/flow` are English words
  (`init`, `auto`, `semi`, `manual`, `help`, `config`, `doctor`, `cases`, `roll`, `yes`); what the author writes after them, in any language.
- `/flow doctor` (F166): the health of the canon across the releases: `flow.py --doctor`, pasted as it prints, every block
  of it: the verdict (✅ quiet, 💊 a warning, ⚠️ time for the remedy, 🛑 urgent), the dossier (one line per measure
  that was ever in alert, its distance from green release by release), the episodes of alert and how each ended, and
  the treatment: the smallest sequence of remedies, one per release, the most urgent first. It only reads. End with
  the command of the first remedy of the treatment (`/canon <remedy>`), not run; with none to take, with the `👉`
  of `flow.py --next`. A project with no release measured yet → say so in one line: the canon is measured when a
  release is composed.
  - **A remedy is due** (F167: ⚠️ or 🛑, and the screen ends with its own `👉`): the process calls the doctor. The
    header of every reply carries the alert, and before anything new starts `flow.py --next` names `/flow doctor`.
    Ask the author, in one line with the first remedy and what it treats: yes or no. Never answer for them in
    `semi` or `manual`.
  - `/flow doctor yes` (a yes to that question, `/f`; in `auto`, the loop by itself): `/canon <remedy> --dont-ask` for the first
    remedy. The diagnosis confirmed → `flow.py --doctor yes`, which keeps the answer, and its items enter the plan at the
    head of the track, before the author's next item (`/roadmap`). End with the command that builds the first of them. Not
    confirmed → `flow.py --doctor unconfirmed`, its line relayed with what the reading found: nothing was accepted, no item
    enters, and the doctor asks again when the next release is measured.
  - `/flow doctor no` (a no): `flow.py --doctor no`, its line relayed. Nothing else changes: the alert stays in every
    header, and the question comes back when the next release is measured. Never argue with a no.
  - At 🛑 a release closes only with the author's explicit yes (`/release --close`), whatever was answered here.
  - **By the limits of the project** (F168): the levels start where `remedy` of `flow.json` says (below, `/flow
    config --remedy`), and the screen prints those limits when they are not the standard. With `remedy: off` the
    screen ends with a 🔕 line: here nothing asks and no close is held, so do not ask either; the alert stays in the
    header, and `/flow doctor yes` or `no` still keep the author's answer when they give one.
- `/flow config`: the flags this project keeps (contract, section 3): `flow.py --config`, pasted as it prints.
  `/flow config --subagents --no-hostile` → `flow.py --config subagents,no-hostile`, which writes them in
  `flow.json` and prints the same table; the author typing it is the yes. A refusal is relayed as it prints.
  `/flow config --effort low` → `flow.py --config --effort low` keeps the effort (low, medium, high: contract,
  section 3); `/flow --effort high` holds for one call: `flow.py --auto --effort high`, which puts it in `run`.
  `/flow --high attack` raises one station of the build for this call (contract, section 3): `flow.py --auto --high attack`; it is
  never kept. What each station runs → `flow.py --engine`, pasted as it prints.
  `/flow config --language en` → `flow.py --config --language en` keeps the language Flow prints in here (F47: `en`,
  `pt`; one with no file is refused by name). The plan is not rewritten: only what Flow says around it changes.
  `/flow config --remedy late` → `flow.py --config --remedy late` keeps when the doctor speaks here (F168: `early`,
  `standard`, `late`, `off`; another word is refused by name; contract, section 3). With none kept, the effort says
  it. Numbers of the project's own are written in `flow.json` by the author's hand: never write them for them
  without being asked, and never turn the doctor `off` by yourself.
- `/flow manual`: writes `"mode": "manual"`; nothing to check. The author moves between the three as
  the project moves (decision 0009): `auto` to prototype fast, `semi` and `manual` to work the details.

- `/flow cases` (F234): what varies in the hand test of this project, and which cases were already played:
  `flow.py --cases`, pasted as it prints. It works in every mode, and with text it is no idea for `/roadmap`:
  `/flow cases character: Ana, Rui; job: smith, doctor` → write `.claude/flow-cases.json`, `{"character": ["Ana", "Rui"],
  "job": ["smith", "doctor"]}`, in the author's names and order; then run `--cases`, which refuses a file it cannot read.
  A file already there: add to it what was said, take out only what they asked to take out, and show the change in one
  line. A project whose content already lists these values writes that file by a tool of its own, run by the author or by its
  tests: then change nothing by hand. Flow only reads the file, and never runs a command it finds in a repo.
- `/flow roll` (F235): the case to play now, and why: `flow.py --roll`, pasted as it prints. Asked again, or "another one" → the
  next number, `--roll 2`, `--roll 3`, until a case is played. Text after it that names what they want to try is no roll: say it is
  a fine case as it is. It works in every mode, and builds nothing.

## 5. `/flow init`

Starts Flow in the current repo, by the start of **No project here yet**, above: its three questions come after the
reading below, which guesses "What is it?", and their answers fill what follows. Read first: the README, the manifest (`pyproject.toml`,
`project.godot`, `package.json`...), `CLAUDE.md`, the git branches and remotes, the plan and process
files the repo already keeps (in `.claude/` or `docs/`), and a workspace above. Then propose, and write only after a yes:

0. **The preset** (contract, section 2). `/flow init <preset>` takes it. With none, it is `indie`, and one question is
   asked only of who answered "developer" at the start, or when the repo shows other people,
   recommending the one the repo suggests: who else works here, and where does the scope come from?
   Alone on your own project → `indie`; alone for a client → `client`; a few people → `team`; inside a
   company's process, with a tracker → `corporate`. `flow.py --preset <name>` prints the `flow.json` to
   start from. Say in one line what the preset decided (`ship`, `review`, `tracker`, `origin`), so the
   author can change one field instead of the preset. A library other projects depend on is worth
   `ship: pr` even when its author is alone: the PRs are the history its users read.
1. **`.claude/flow.json`**, from the preset: title (with an emoji the user may change), `ids` (letters
   for the areas the user names; default `F` for features and `T` for tools and process; never `R`,
   `P` or `L`, which name requests, packs and releases), the version file the repo already has (none → `VERSION`, born `0.0.0`: the first piece that enters `dev` makes it `0.0.1`), the hand-test item
   (`T1`), `git` true when the docs are committed, `branches` (the names the repo uses; propose `dev`
   and `main`), `provider` (`github` only when `gh` is installed and the remote is GitHub; else `none`,
   and say what `/pr` will leave to the author), `uses` (each submodule or vendored checkout that is a
   project of the workspace, by its name there), `limits`, `size` (only when the preset brings one),
   `ledger` (and its path in the repo's `.gitignore`: it is never committed), `language` (the one the author writes
   in, when Flow has a file for it; `flow.py --preset <name> --language <code>` carries it). `root` is the folder of the
   project's own git repo: when `.claude/` sits outside the repo (one level above it, say), `root` names
   the repo's folder, or `--sync` and `--ledger` read a repo above. A plan config the repo already keeps
   in `.claude/` becomes `flow.json`, its fields kept where they match. `mode`: from the answer of the start
   (never → `auto`, a little → `semi`); a developer is asked, in the same question
   as the preset, recommending `auto` (you say what you want and test; Flow does the rest), `semi` when
   the author wants to approve the plan of each release first, `manual` to drive each step. `explain` and `effort` come from the answers of the start: never programmed →
   `"explain": "result"`, a little → `"plain"` (contract, section 9).
2. **`.claude/flow.md`**, short, with the sections the contract lists as the project's (where things
   live, ids and areas, how behavior is written, validation, version and build, commits, subagents,
   closing report). Fill what the repo shows; leave the rest as questions in the reply, not guesses in
   the file. A process file the repo already keeps in `.claude/` becomes `flow.md`, its content kept.
   A new project also gets here the recipe the start picked, with its `.flow/layers.toml` (F237); a repo with code does not.
3. **`docs/ROADMAP.md`** and **`docs/CHECKLIST.md`** when missing, with the tables the script reads, their headers in
   the project's language (`headers` of `flow.py --words`; in English they are):
   `| Release | Packs | What the author sees | Id |`, `| Id | Pack | Features | Release |`,
   `| Id | Item | Release |` in the roadmap; `| Id | Feature | Depends on | State | Proof |` in the
   checklist, with the hand-test item `T1` open.
4. **The integration branch**, in every preset that names one, when it does not exist: after the commit with the files above,
   `git switch -c <integration>` from `<stable>` (in a new repo, `git init -b main`, then `dev`). The features leave from it and come
   back to it; push only with `--act`.

5. **The workspace,** when there is one above: propose the line that names this project in its
   `flow-workspace.json`, and write it only if this session is the one opened in the workspace folder;
   otherwise print the line for the session that owns it.

End with `flow.py` run once on the new files, and `/roadmap` as the next step.

**The first project, guided (F18).** It is the start (**No project here yet**, F136) answered "never": `indie`,
`mode: auto` and `explain: result`; `git init` when there is no repo; the files written as above. With no wish typed,
its question comes before the three: "what do you want to build? tell it your way, in a few sentences". The author
learns the cycle by going round it, each step saying where it is (📍), never by reading about it first. Point to
`flow-commands.html` of the Flow folder once, at the end of the first report.

### `/flow init workspace`

For a folder above several projects (an engine and the games that use it, a client's repos). Read the
folders below, two or three levels, for git repos, manifests and Flow files. Propose, and write
only after a yes, `.claude/flow-workspace.json`: a title, `projects` (a short lowercase name for each,
the one the others will write in their requests, and the folder that holds, or will hold, its
`.claude/`), and `home` (the project this folder's session works on; leave it out when the folder is
only a lookout). It writes nothing inside the projects: each one is started by `/flow init` from its own
folder. End with `flow.py --workspace`.

## 6. Close

End with the `👉` command again, alone on the last line, so the next move is one copy away. Do not run it.
