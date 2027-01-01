---
name: release
description: Plan, follow and close a release of a Flow project. --plan composes the next release (from packs given from above, or harvested from what is in dev); bare shows where a release stands; --close checks the gate (the scope in dev, the author's hand test of the dev build), opens the PR from the integration branch to the stable one, and with --act merges it and tags the version. A release closes only after the author tests it by hand. Use when the user runs /release, asks what goes in the next version, what is missing for a version, whether it can ship, or to close or tag a release.
argument-hint: "[release] [--plan | --close] [--act] [--tracker]"
---

# /release

Read `${CLAUDE_SKILL_DIR}/../flow/contract.md` first, then `.claude/flow.md`. This skill owns
**dev → done**. `FLOW` is `python "${CLAUDE_SKILL_DIR}/../flow/scripts/flow.py"`.

A release has a name and no number while it is open ("A banda"); it takes the version the integration
branch is at when it closes, and its row in the Releases table starts with that number ("0.4.0 A banda").

## Bare: where it stands

`FLOW --sync`, then `FLOW`. For the named release (or the first open one): `FLOW --pack "<release>"`, pasted as it prints (the
table of `/pack`), then what is in `dev`, what is still `todo` or `doing`, whether the hand test of the current dev
version is recorded, and what waits for the author. End with `FLOW --next`.

## --plan

Composes the next release, as a proposal the author accepts or cuts.

- **Planned** (the scope came from above, unfolded by `/roadmap`): show its packs and features by
  dependency, then by value; what is not yet planned in features goes back to `/roadmap unfold`.
- **Harvested** (the author builds from the backlog): propose the packs that make one playable step,
  something the author can test by hand, not a pile of features; or, at the end, take what is already in
  `dev` as the release.
- A release takes packs whole. To ship part of a pack, split it in the roadmap first.
- **The remedy first (F167).** The header carries the doctor's alert (`- ⚠️` or `- 🛑`, ending in `/flow doctor`)
  → a remedy is due and was not accepted: answer it before composing, as `/flow doctor` says. Accepted, its items
  are at the head of the track and their pack is the first of this release, before the author's packs. One remedy
  per release. Refused, say so in one line with the plan: the alert goes on.
- Write, after a yes: the row in the Releases table (`| Release | Packs | What the author sees |`), with its
  origin, and the release of each pack; the checklist sections of its packs, one line per feature with
  its proof (how we will know it works). With `--tracker`, the release's items on the tracker; without
  it, the list under **Tracker (you apply)**.

## --close (gate G4)

1. **The scope.** Every feature of the release is `dev` or `done`; one with a ✋ is the author's, holds nothing and stays as it is in step 6 (F259). A planned release with features
   missing: list them, and close only with the owner's yes that cuts them (the cut ones go back to the
   backlog, out of the release). A small idea of the notes still open needs no yes: the approval lets it go (F258, `FLOW --next`
   names it), and it goes after the pointer, out of the release. A harvested release is what is in `dev`.
2. **The hand test.** The author tested the build of the current dev version and the notes went through
   `/test-notes`: the hand-test item (`hand_proof`) has a line for this version, with what the author
   felt. No line → stop: the release waits for the author. Loose notes still waiting (`FLOW --note`) → paste them and ask whether
   `/test-notes` triages them first or they stay for the next version: one of them may be a correction of this one. **A library that names `provers`** (contract, section
   10) is tested through them: when `FLOW --next` says the rc was proven by them (`was proven by`), the hand test is theirs. Paste the `🧪`
   table of `FLOW --inbox` in the report. The line of the hand-test item is written only in step 6, with the rest
   of the close, never here: the date, the version, the rc, the names of the provers, "ok". It names no other
   version (not the one a prover was at): an entry proves the version it starts with. When `--next`
   says what the proof waits for, relay that line and stop. Tests and simulations alone never close it.
   **The brake (F167):** `FLOW --doctor --json` after the release's canon; `level` 3 (🛑 urgent; `FLOW --next`
   says it on its line) → paste the verdict and the treatment of `FLOW --doctor` and close only with the author's
   explicit yes to it, even with `--dont-ask` and in `auto`. A remedy accepted does not lift it: the measure of the
   next release does. A project that keeps `remedy: off` (F168: `off` is true in that JSON, and `FLOW --next` says
   no hold) is not held: paste the verdict all the same, and go on.
3. **The validation** of `flow.md` on the integration branch, once. **The canon:** when the ledger has no
   `kind: canon` line for this version (a release composed by `--plan`, not by `/feature --release`), run
   `FLOW --canon "<release name>"` now. Its block goes in the PR body and in the report, as it printed
   (contract, section 9; with `explain: result`, in neither).
4. **The PR to stable:** title `<version> <release name>`, body with the packs, the features and the hand
   test. Bare: print it and the compare URL. With `--act`: open it, and merge it only when the user
   named the merge in this request (`/release --close --act merge`), with a merge commit.
5. **The tag:** with `--act`, `git tag -a v<version> -m "<release name>"` on the merge in `stable`, and
   push the tag. Bare: print the commands.
6. **Write:** the version at the start of the release's row (the next merge into the integration branch opens the
   next release: it moves `y` and zeroes `z`); the features `done`, each with the version
   in the last column of its row in the backlog; the hand-test line closed;
   `FLOW --ledger <the stable branch before the merge> --kind release --ids <ids> --model <model>`.
7. **Who was waiting.** In a workspace, `FLOW --inbox`: for each request this release delivered, one
   line in the report with the asker, the request and the version, and the step that is the asker's own
   (update its checkout to `v<version>`, then close the request). Nothing is written in the asker's
   files.
8. **The message to send (T68).** The report ends with it, alone in a code block, ready to paste to who uses the
   project, in their language, for someone who is not a developer:

   ```text
   New <project>.
   <what they will notice, up to three lines>
   <how to get it, one line>
   ```

   - **Three lines at most** of what changed, one sentence each, in everyday words: what they will see or can now do.
     No id, no version number, no word of the process, no emoji, no bold. A command only when they type it.
   - More than three → the three they will notice first; the rest stays in the changelog. Nothing they would
     notice → one line: "Only fixes inside."
   - **How to get it** comes from `flow.md` (version and build). Not said there → ask the author, and offer to
     write it there.
   - It is sent only after the release is published: say so in one line above the block. The author sends it.

## Rules

- Never close on green tests alone; never tag without `--act`; never delete a branch.
- In a project with no integration branch (`ship: direct`), `--close` is steps 1, 2, 3, 6, 7 and 8, and the
  tag with `--act`.
