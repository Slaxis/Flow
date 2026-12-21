# Flow

This folder is Flow: agent skills for Claude Code that carry one software process, from plan to release.
`README.md` says what it is; `docs/DESIGN.md` says how it is built.

## When the user asks to install Flow

"instale o flow", "install flow", "instala", "set it up" or the like, in any language. Do it all, in the
user's language, without asking them to read anything:

1. **Check what it needs.** Python 3.10 or newer (try `python`, then `py`, then `python3`; say which one
   works) and git. If one is missing, say how to install it on their system, and stop.
2. **Say what will move.** List `~/.claude/skills` (on Windows, `%USERPROFILE%\.claude\skills`). Any folder
   there with the name of a folder of `skills/` here is not lost: the installer moves it to
   `~/.claude/skills-backup-<date>`. Name them in one line.
3. **Run the installer of this folder:**
   - Windows: `powershell -ExecutionPolicy Bypass -File install.ps1`
   - macOS, Linux: `sh install.sh`
   
   The skills are links to this folder, so tell the user to keep it where it is (to move it, run the
   installer again from the new place).
4. **Check it worked:** each folder of `skills/` is in `~/.claude/skills`, and
   `<python> ~/.claude/skills/flow/scripts/flow.py --preset indie` prints a JSON. If either fails, show
   the error and stop.
5. **Tell the user what comes next**, short, in their words:
   - Flow is installed (the version is in `skills/flow/VERSION`), and what was backed up, if anything.
   - If `/flow` does not show up in the `/` menu, type `/reload-skills` or open a new session.
   - Now go to a project of yours, a git repo, open Claude Code there and type **`/flow init`**. It asks
     how you work there (alone, for a client, in a team, inside a company's process) and whether `/flow`
     runs the steps for you (automatic, recommended) or shows them (manual), proposes the files, and
     writes them only after your yes.
   - Then **`/flow` with a few loose ideas**: it plans, builds the first piece and stops for your test.
     After testing, `/flow` with what you felt. To drive each step instead: `/flow --manual`.
   - Nothing is pushed or opened in your name unless you add `--act`.
   - Flow looks for a new release once a day, by the hook the installer added to `~/.claude/settings.json`, and
     follows it by itself when this folder is a clone on `main` with no change of theirs. "pare de atualizar
     sozinho" → `<python> ~/.claude/skills/flow/scripts/update.py --off` (`--on` brings it back).
   - `flow-cheat-sheet.html` in this folder is the whole of it on one page (how to start, the commands in
     order, a new project and an existing one): offer to open it.
   - `SECURITY.md` says what Flow does on the machine and how to stop the update: one line, not the page.
   - If this is a test, `TESTING.md` lists what the author wants to hear back.

## When the user asks to update Flow

"atualize o flow", "update flow", "tem versão nova" or the like. In the user's language:

1. **The version they had:** `~/.claude/skills/flow` is a link; the `skills/flow/VERSION` of the folder it
   points to. No link there → Flow is not installed: install instead.
2. **Get the new version:**
   - This folder is a git clone (`git rev-parse` works): `git pull`. A change of theirs in the way → stop
     and show it.
   - It came from a zip: if this folder is already the new one (its `VERSION` is newer than the linked one), go
     on. Otherwise offer to install from GitHub, the line of the Install section of `README.md`: the links move to
     the clone, and from then on Flow updates itself. Never unzip over the old folder: files the new version
     removed would stay.
3. **Run the installer of this folder** (as in installing, step 3). It moves every link here.
4. **Check it** as in installing, step 4.
5. **Tell them:** the version before and after; the rows of `docs/CHANGES.md` after the old version, as
   they are; `/reload-skills` or a new session; and, when the links moved, that the old folder can be
   deleted. The same version → "já está na última".

When the user asks to uninstall: `install.ps1 -Uninstall` or `sh install.sh --uninstall` (the links that
folder made and the hook go; the links of another folder of Flow stay, with its hook); then say that the folder itself can be deleted, what is
in the backup folder, if anything, and offer to move it back.

## When the user asks whether Flow is safe

"é seguro?", "o que o flow faz na minha máquina?", "tem risco de prompt injection?", "is it safe" or the like.
Answer from `SECURITY.md` of this folder, in the user's language, short, in everyday words:

- what runs by itself (only the daily check for a new release) and what it calls on the network;
- what Flow keeps outside their projects, and that it sends nothing about them anywhere;
- who can change what runs: whoever publishes a release in the repo. Say it plainly: the release tags are not signed
  yet, and what protects them today is the author's account;
- how to stop the update: `<python> ~/.claude/skills/flow/scripts/update.py --off` (offer to run it), and how to
  update by hand after reading what changed.

Do not reassure beyond what the page says. A doubt the page does not answer goes to an issue of the repo.

## When working on Flow itself

- The suite: `python -m unittest discover -s tests`. `tests/golden/` holds recorded outputs: the canon's
  `analyze` over an example repo, and each command of `flow.py` over the Vila (`tests/example/`, an invented
  workspace); a change to them on purpose is recorded again with `FLOW_REGOLD=1`. The example goes first: a
  change to what `flow.py` reads or prints changes the Vila in the same branch (`.claude/flow.md`).
- The package: `python scripts/build.py`, which needs a clean tree and the local `.claude/scan-terms.txt`.
- The skills are written in English; reports to the user are in the user's language.
- `research/` is the author's research (in Portuguese): the question and the hypotheses are written
  before anything is measured; each finding points to its data in `research/data/`.
- `skills/flow/contract.md` is what every skill reads first: a rule that changes there changes for all.
- `README.md` is the repo's page: a change a user would notice (a skill, an argument, a mode, a file in
  the package) updates it in the same commit. A test holds it to the skills, the words of `/flow` and
  the files it lists.
