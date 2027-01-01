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
   - Now go to a project of yours, a git repo, open Claude Code there and type **`/flow` and what you want**.
     It asks three quick things (do you program, what is it, how much care), shows what it understood and, with
     your yes, prepares the project, builds the first piece and stops for your test. After testing, `/flow` with
     what you felt.
   - The answers are kept in that project and may differ in the next one; `/flow config` changes them. With no wish
     yet, `/flow init` asks the same.
   - Nothing is pushed or opened in your name unless you add `--act`.
   - Flow looks for a new release once a day, by the hook the installer added to `~/.claude/settings.json`, and
     follows it by itself when this folder is a clone on `main` with no change of theirs; the first `/flow` after an
     update opens with what changed. "pare de atualizar
     sozinho" → `<python> ~/.claude/skills/flow/scripts/update.py --off` (`--on` brings it back).
   - `flow-cheat-sheet.html` in this folder is a wish, the installation and the three commands to get by, on one screen: offer to open it. Every command is in
     `flow-commands.html`: name it, no more.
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
5. **Tell them:** the version before and after; the rows of `docs/CHANGES.md` after the old version, said
   in their language (the file is in English); `/reload-skills` or a new session; and, when the links moved, that the old folder can be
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
- The skills and everything in the package are written in English. What `flow.py` prints comes from
  `skills/flow/lang/<code>.json`, one file per language with the same keys: a new text enters every file, and the
  scripts hold no text for the author. Reports go in the language of the project.
- `research/` is the author's research (in Portuguese): the question and the hypotheses are written
  before anything is measured; each finding points to its data in `research/data/`.
- `skills/flow/contract.md` is what every skill reads first: a rule that changes there changes for all.
- `README.md` is the repo's page: a change a user would notice (a skill, an argument, a mode, a file in
  the package) updates it in the same commit. A test holds it to the skills, the words of `/flow` and
  the files it lists.
