# Testing Flow

Thank you for testing! What you find here decides what changes in the next release.

## What it is

You tell Claude Code what you want in your project and test the result. Flow does the rest: it writes down the
request, writes the code and the tests, puts together a new version and stops when it is your turn to test.

👉 **Open `flow-cheat-sheet.html`, in this folder.** It is one screen: a wish, the installation and the three commands to get by.
When you want to know more, `flow-commands.html` has every command, two examples and what each word means.

## Install (5 minutes)

You need [Claude Code](https://code.claude.com), Python (3.10 or newer) and git.

1. Paste one line into the terminal. On Windows, in PowerShell:

   ```powershell
   irm https://raw.githubusercontent.com/Slaxis/Flow/main/install.ps1 | iex
   ```

   On Mac or Linux:

   ```sh
   curl -fsSL https://raw.githubusercontent.com/Slaxis/Flow/main/install.sh | sh
   ```

2. In Claude Code, type `/reload-skills`, or open a new session.

The installer checks whether anything is missing and says what. If you already had a command with the same name, it is
kept in a backup folder; nothing is deleted.

## The test (20 minutes)

Use a project of yours, with git. If you are afraid of breaking it, make a copy first.

1. **`/flow init`**: it asks how you work (alone, for a client, in a team) and the mode.
   Choose **auto** if you don't know. It shows the files it is going to create and creates them only after your yes.
2. **`/flow` + what you want**, the way you would say it: "I want an export button, and the search is slow".
   It plans, builds and stops, asking for your test.
3. **Test it for real** and write **`/flow` + what you found**: "exporting worked, the search is still slow".
   It turns that into new requests and goes on. When it is good, `/flow looks good` closes the version.

Shortcut: `/f` is the same as `/flow`, and `/f` alone means "go on" (`/flow yes`).

**What we most want to see tested:** before handing it to you, another agent, one that did not write the code, tries to
break what was built. That is the hostile review. It comes turned on, and `/hostile` alone suggests 5 spots of your project to
attack and waits for you to choose. What it finds enters your plan by itself, already with a priority. Each attack spends a good deal of your Claude limit.

🔒 It never publishes anything in your name (GitHub, PR, tag) and never closes a version without your test.

If you get stuck: `/flow --manual` shows where you are. If `/flow` does not show up, type `/reload-skills`
or open a new session.

## What I want to know

- **Where did you get stuck?** Paste the message that showed up.
- **What was too much?** Too many questions, text too long, a step that made no sense?
- **What was missing?** Something of the way you work that did not fit?
- **Did the hostile review find anything?** Was it a real bug, or a false alarm?
- **Did the cheat sheet help?** Did you understand what to do with it alone?
- Your system (Windows, Mac, Linux) and the mode you chose.

Send it however it comes out: as bullet points, in a voice message, in a screenshot, or in a
[GitHub issue](https://github.com/Slaxis/Flow/issues).

## Updating and uninstalling

- **New version:** Flow looks for one once a day, when you open a session, and updates itself. It tells you
  when it did. If you changed its files, it only tells you that a version came out.
- **Installed it from the zip?** Paste the install line. The commands start using the copy from GitHub, and the old
  folder can go to the trash.
- **Is it safe?** Ask Claude Code, in any project: **is flow safe?** It answers from
  `SECURITY.md`: what runs by itself, what goes to the network, who can change that and how to turn the update off.
- **Removing Flow:** open Claude Code in the folder `.claude/flow`, inside your user folder, and type
  **uninstall flow**.

## For those who want more

`README.md` (the summary, in English), `docs/CHANGES.md` (what changed in each version) and
`skills/flow/contract.md` (the rules every command follows).
