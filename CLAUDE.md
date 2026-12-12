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
     how you work there (alone, for a client, in a team, inside a company's process), proposes the files,
     and writes them only after your yes.
   - Then `/roadmap` with a few loose ideas, `/checklist` for the next 10, and `/feature <id>` on a small
     one. `/flow` anytime says where you are and what to run next.
   - Nothing is pushed or opened in your name unless you add `--act`.
   - If this is a test, `TESTING.md` lists what the author wants to hear back.

When the user asks to uninstall: `install.ps1 -Uninstall` or `sh install.sh --uninstall`; then say what is
in the backup folder, if anything, and offer to move it back.

## When working on Flow itself

- The suite: `python -m unittest discover -s tests`. The package: `python scripts/build.py`, which needs
  a clean tree and the local `.claude/scan-terms.txt`.
- The skills are written in English; reports to the user are in the user's language.
- `skills/flow/contract.md` is what every skill reads first: a rule that changes there changes for all.
