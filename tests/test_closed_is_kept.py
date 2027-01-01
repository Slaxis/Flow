"""F256: a version the author approved and closed is kept, merged in `stable` and tagged, before anything new is built; and what is kept is exactly what
was tested. Read from git each time. With no remote it is made here; with one, it is the author's."""
import json
import re
import shutil
import subprocess
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_packs_of_the_release as packs_of  # noqa: E402

WHO = ["-c", "user.name=Ana", "-c", "user.email=ana@example.com"]
NOT_FOR_WHO_NEVER_PROGRAMMED = re.compile(r"\bPRs?\b|merge|\btag\b|branch|github", re.I)


class Kept(packs_of.Written):
    """A game with 0.1.0 tested, approved and closed in `dev`, and `main` still at the start."""

    def setUp(self):
        super().setUp()
        self.git("init", "-q", "-b", "main")
        for key, value in (("user.name", "Ana"), ("user.email", "ana@example.com"), ("commit.gpgsign", "false"), ("tag.gpgsign", "false"), ("core.autocrlf", "false")):
            self.git("config", key, value)
        self.plan("todo")
        self.put("VERSION", "0.0.0\n")
        self.put(".gitignore", ".claude/flow-ledger.jsonl\n")
        self.start = self.commit("the start")
        self.git("switch", "-qc", "dev")

    def git(self, *args, ok=True):
        run = subprocess.run(["git", "-C", str(self.dir), *args], capture_output=True, text=True, encoding="utf-8")
        if ok:
            self.assertEqual(run.returncode, 0, run.stderr)
        return run.stdout.strip() if run.returncode == 0 else None

    def put(self, name, text):
        path = self.dir / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(text.encode("utf-8"))

    def commit(self, message):
        self.git("add", "-A")
        self.git("commit", "-qm", message)
        return self.git("rev-parse", "HEAD")

    def plan(self, f1, release="Casa", mode="auto", after="todo", **cfg):
        self.write({"F1": (f1, ""), "F2": (after, "")}, [("P1", "Um", "F1", release), ("P2", "Dois", "F2", "Rua")],
                   [(release, "P1"), ("Rua", "P2")], mode)
        path = self.dir / ".claude/flow.json"
        path.write_text(json.dumps({**json.loads(path.read_text(encoding="utf-8")), "git": True, "branches": {"integration": "dev", "stable": "main"}, **cfg}),
                        encoding="utf-8")

    def line(self, kind, at, **more):
        path = self.dir / ".claude/flow-ledger.jsonl"
        with path.open("a", encoding="utf-8") as f:
            f.write(json.dumps({"at": at, "kind": kind, "version": "0.1.0", **more}) + "\n")

    def built(self, **cfg):
        """The version built and composed, and the line of its batch."""
        self.put("game.js", "play()\n")
        self.put("VERSION", "0.1.0\n")
        self.plan("dev", **cfg)
        self.tested = self.commit("F1: in dev, version 0.1.0")
        self.line("feature", "2027-01-01T10:00:00-03:00", ids=["F1"], head=self.tested[:7])
        self.line("notes", "2027-01-01T11:00:00-03:00", approve=1, fates={"approved": 1}, notes=1)

    def close(self, **cfg):
        self.plan("done", release="0.1.0 Casa", **cfg)
        self.closed = self.commit("Release 0.1.0 Casa closed in the plan")
        return self.closed

    def closed_here(self, **cfg):
        self.built(**cfg)
        self.close(**cfg)

    def step(self):
        return json.loads(self.flow("--auto"))

    def main(self):
        return self.git("rev-parse", "main")

    def assertNothingWritten(self, says):
        self.assertIn(says, self.flow("--keep", ok=False))
        self.assertEqual((self.main(), self.git("tag")), (self.start, ""))

    def assertKept(self):
        self.assertEqual(self.git("rev-parse", "main^{tree}"), self.git("rev-parse", f"{self.closed}^{{tree}}"), "exactly what was closed")
        self.assertEqual(self.git("rev-parse", "v0.1.0^{commit}"), self.main())
        self.assertIsNotNone(self.git("merge-base", "--is-ancestor", self.closed, "main", ok=False))


class TheNextStep(Kept):
    def test_what_is_closed_and_not_kept_comes_before_anything_new_in_every_mode(self):
        self.closed_here()
        for mode in ("auto", "semi"):
            self.plan("done", release="0.1.0 Casa", mode=mode)
            step = self.step()
            self.assertEqual((step["run"], step["stop"], step["kind"]), ("/release --close", False, "keep"), mode)
            self.assertIn("v0.1.0", step["why"])
            self.assertIn("/release --close", self.flow("--next"))
        self.plan("done", release="0.1.0 Casa", mode="manual")
        self.assertTrue(self.flow("--next").startswith("👉 `/release --close`"), self.flow("--next"))

    def test_the_table_and_the_pointer_say_the_same_step(self):
        self.closed_here()
        road = self.road.read_text(encoding="utf-8")
        self.road.write_text(road + "\n## Trilha\n\n| Ponteiro | Trilha |\n|---|---|\n| F2 | F1, F2 |\n", encoding="utf-8")
        for args in (["--pack"], ["--leap"], ["--next"]):
            out = self.flow(*args)
            self.assertIn("/release --close", out, args)
            self.assertNotIn("/feature", out, args)

    def test_it_comes_before_what_is_underway_and_goes_away_once_kept(self):
        self.closed_here()
        self.plan("done", release="0.1.0 Casa", after="doing")
        self.assertEqual(self.step()["kind"], "keep")
        self.flow("--keep")
        self.assertEqual(self.step()["ids"], ["F2"])

    def test_with_nowhere_to_keep_it_there_is_nothing_to_ask(self):
        for branches in ({"integration": "dev"}, {"integration": "dev", "stable": "dev"}, {"stable": "main"}, {"integration": "dev", "stable": "nobody"}):
            with self.subTest(branches):
                self.closed_here() if not self.git("rev-parse", "-q", "--verify", "dev~1", ok=False) else None
                self.plan("done", release="0.1.0 Casa", branches=branches)
                self.assertNotEqual(self.step()["kind"], "keep")
                self.assertIn("Nada a guardar", self.flow("--keep"))

    def test_only_the_last_closed_release_is_asked_for(self):
        self.closed_here()
        self.put("game.js", "play(2)\n")
        self.put("VERSION", "0.2.0\n")
        text = self.road.read_text(encoding="utf-8").replace("| Rua | P2 |", "| 0.2.0 Rua | P2 |")
        self.road.write_text(text, encoding="utf-8")
        self.commit("0.2.0 closed")
        self.assertIn("v0.2.0", self.step()["why"])
        self.flow("--keep")
        self.assertEqual(self.git("tag"), "v0.2.0", "the older one went with it")
        self.assertNotEqual(self.step()["kind"], "keep")

    def test_the_close_with_no_remote_keeps_it_and_names_nothing_of_git(self):
        self.built()
        step = self.step()
        self.assertEqual((step["run"], step["kind"]), ("/release --close", "close"))
        self.assertIn("guarda a versão", step["why"])
        self.assertNotRegex(step["why"], NOT_FOR_WHO_NEVER_PROGRAMMED)


class WhatIsKept(Kept):
    def test_it_is_what_was_closed_with_no_checkout(self):
        self.closed_here()
        self.assertIn("v0.1.0 guardada", self.flow("--keep"))
        self.assertKept()
        self.assertEqual(self.git("branch", "--show-current"), "dev")
        self.assertEqual(self.git("status", "--porcelain"), "")
        self.assertEqual(self.git("for-each-ref", "--format=%(contents:subject)", "refs/tags/v0.1.0"), "Casa")

    def test_what_came_after_the_close_stays_out_and_it_says_so(self):
        self.closed_here()
        self.put("game.js", "play(3)\n")
        self.commit("F2: not tested")
        self.assertIn("fica de fora", self.flow("--keep"))
        self.assertKept()
        self.assertEqual(self.git("show", "main:game.js"), "play()")

    def test_the_uncommitted_changes_of_the_author_are_not_touched(self):
        self.closed_here()
        self.put("game.js", "mine()\n")
        self.put("new.txt", "mine\n")
        self.git("add", "new.txt")
        was = self.git("status", "--porcelain")
        self.flow("--keep")
        self.assertKept()
        self.assertEqual(self.git("status", "--porcelain"), was)
        self.assertEqual((self.dir / "game.js").read_text(encoding="utf-8"), "mine()\n")
        self.assertEqual(self.git("stash", "list"), "")

    def test_code_changed_between_the_test_and_the_close_is_not_what_was_tested(self):
        self.built()
        self.put("game.js", "other()\n")
        self.commit("a last touch")
        self.close()
        self.assertNothingWritten("game.js")

    def test_a_batch_recorded_after_the_approval_is_not_what_was_tested(self):
        self.built()
        self.put("game.js", "other()\n")
        late = self.commit("F2: with no new version")
        self.line("feature", "2027-01-01T12:00:00-03:00", ids=["F2"], head=late[:7])
        self.close()
        self.assertNothingWritten("game.js")

    def test_the_notes_and_the_pages_between_them_change_nothing(self):
        self.built()
        self.put("docs/CHANGES.md", "0.1.0\n")
        self.commit("the notes of the test")
        self.close()
        self.flow("--keep")
        self.assertKept()

    def test_a_close_that_is_not_committed_is_committed_first(self):
        self.built()
        self.plan("done", release="0.1.0 Casa")
        self.assertNothingWritten("faça o commit antes")

    def test_a_stable_branch_that_went_its_own_way_is_never_forced(self):
        self.closed_here()
        self.git("switch", "-q", "main")
        self.put("hotfix.js", "x\n")
        self.start = self.commit("a fix made here")
        self.git("switch", "-q", "dev")
        self.assertNothingWritten("nada é forçado")

    def test_a_stable_branch_open_in_a_folder_is_not_moved_under_it(self):
        self.closed_here()
        self.git("worktree", "add", "-q", str(self.dir / "other"), "main")
        self.assertNothingWritten("está aberta em")


class WhatWasTested(Kept):
    """The commit the author's notes were typed at; for a line of before, the last batch recorded in the version before them. Contents, never history."""

    def notes(self, **more):
        return json.loads([l for l in (self.dir / ".claude/flow-ledger.jsonl").read_text(encoding="utf-8").splitlines() if '"notes"' in l][-1])

    def no_ledger(self):
        (self.dir / ".claude/flow-ledger.jsonl").unlink()

    def test_the_notes_keep_the_commit_they_were_typed_at_and_it_is_what_was_tested(self):
        """A last touch after the batch was recorded and before the test was tested with it."""
        self.built()
        self.no_ledger()
        self.put("game.js", "play(1)\n")
        tested = self.commit("a touch before the test")
        self.flow("--notes", "0.1.0", "--fates", "aprovou=1")
        self.assertEqual(self.notes()["head"], tested)
        self.close()
        self.flow("--keep")
        self.assertKept()

    def test_code_changed_after_the_approval_is_said_before_the_close(self):
        for mode in ("auto", "manual"):
            with self.subTest(mode):
                self.built(mode=mode) if mode == "auto" else self.plan("dev", mode=mode)
                self.flow("--notes", "0.1.0", "--fates", "aprovou=1")
                self.assertIn("/release --close", self.flow("--next"))
                self.put("game.js", f"other({mode!r})\n")
                self.commit("a last touch")
                self.assertIn("game.js", self.flow("--next"))
                self.assertNotIn("/release --close", self.flow("--next"))
                self.assertEqual(self.step()["kind"], "test")

    def test_the_version_put_back_is_not_born_again(self):
        self.built()
        self.put("game.js", "other()\n")
        self.put("VERSION", "0.2.0\n")
        late = self.commit("F2: version 0.2.0")
        self.line("feature", "2027-01-01T12:00:00-03:00", ids=["F2"], head=late[:7], version="0.2.0")
        self.put("VERSION", "0.1.0\n")
        self.commit("back to 0.1.0, to close it")
        self.close()
        self.assertNothingWritten("game.js")

    def test_the_version_in_another_file_is_not_born_there(self):
        for ledger in (True, False):
            with self.subTest(ledger):
                self.git("switch", "-q", "-C", "dev", self.start)
                self.built()
                self.put("game.js", "other()\n")
                self.put("package.json", json.dumps({"name": "game", "version": "0.1.0"}))
                (self.dir / "VERSION").unlink()
                self.plan("dev", version="package.json")
                self.commit("the version goes to package.json, and a last touch")
                self.close(version="package.json")
                if not ledger:
                    self.no_ledger()
                self.assertNothingWritten("game.js" if ledger else "nada diz qual commit")

    def test_the_same_code_under_another_commit_is_what_was_tested(self):
        self.put("VERSION", "0.1.0\n")
        self.commit("version 0.1.0")
        self.put("game.js", "play()\n")
        self.plan("dev")
        tested = self.commit("F1: in dve")
        self.line("feature", "2027-01-01T10:00:00-03:00", ids=["F1"], head=tested[:7])
        self.line("notes", "2027-01-01T11:00:00-03:00", approve=1, fates={"approved": 1}, notes=1)
        self.git("commit", "-q", "--amend", "-m", "F1: in dev")
        self.close()
        self.flow("--keep")
        self.assertKept()

    def test_with_no_line_of_notes_only_what_did_not_change_since_it_was_born_serves(self):
        """The approval is in the proof of the hand-test item alone: a batch recorded in the version may have come after it."""
        self.built()
        self.no_ledger()
        self.put("game.js", "other()\n")
        late = self.commit("F2: with no new version")
        self.line("feature", "2027-01-01T12:00:00-03:00", ids=["F2"], head=late[:7])
        self.close()
        self.assertNothingWritten("game.js")

    def test_an_rc_in_a_project_that_names_no_provers_says_nothing(self):
        self.built()
        self.no_ledger()
        self.put("game.js", "other()\n")
        self.commit("a touch")
        self.git("tag", "v0.1.0-rc1")
        self.close()
        self.assertIn("game.js", self.flow("--keep", ok=False))
        self.assertEqual(self.main(), self.start)

    def test_notes_that_ask_a_correction_approve_nothing(self):
        self.built()
        self.line("notes", "2027-01-01T11:30:00-03:00", approve=1, correct=1, fates={"approved": 1, "added": 1}, notes=2)
        self.close()
        self.assertNothingWritten("nada diz qual commit")

    def test_notes_that_ask_nothing_and_do_not_say_they_approve_were_closed_by_the_word_of_the_author(self):
        self.built()
        self.line("notes", "2027-01-01T11:30:00-03:00", approve=0, expand=2, fates={"added": 2}, notes=2)
        self.close()
        self.flow("--keep")
        self.assertKept()

    def test_the_texts_that_changed_after_the_test_are_said_and_hold_nothing(self):
        self.built()
        self.put("skills/one.md", "another rule\n")
        self.commit("a text")
        self.close()
        self.assertIn("skills/one.md", self.flow("--keep"))
        self.assertKept()

    def test_a_plan_moved_after_the_close_was_closed_before(self):
        self.built()
        self.close()
        self.line("release", "2027-01-01T12:00:00-03:00", ids=["F1"], head=self.closed[:7])
        self.put("game.js", "play(3)\n")
        self.commit("F2: not tested")
        (self.dir / "plan").mkdir()
        self.git("mv", "docs/ROADMAP.md", "plan/ROADMAP.md")
        cfg = self.dir / ".claude/flow.json"
        cfg.write_text(json.dumps({**json.loads(cfg.read_text(encoding="utf-8")), "roadmap": "plan/ROADMAP.md"}), encoding="utf-8")
        self.commit("the plan in a folder of its own")
        self.flow("--keep")
        self.assertKept()


class WhatStableHas(Kept):
    def squashed(self):
        self.closed_here()
        self.git("switch", "-q", "main")
        self.git("merge", "-q", "--squash", "dev")
        self.commit("squashed by hand")
        self.git("switch", "-q", "dev")

    def next_closed(self):
        self.put("game.js", "play(2)\n")
        self.put("VERSION", "0.2.0\n")
        tested = self.commit("F2: version 0.2.0")
        self.line("feature", "2027-01-02T10:00:00-03:00", ids=["F2"], head=tested[:7], version="0.2.0")
        self.line("notes", "2027-01-02T11:00:00-03:00", approve=1, fates={"approved": 1}, notes=1, version="0.2.0")
        self.road.write_text(self.road.read_text(encoding="utf-8").replace("| Rua | P2 |", "| 0.2.0 Rua | P2 |"), encoding="utf-8")
        return self.commit("0.2.0 closed")

    def test_after_a_squash_made_by_hand_the_next_version_is_kept(self):
        self.squashed()
        closed = self.next_closed()
        self.flow("--keep")
        self.assertEqual(self.git("rev-parse", "main^{tree}"), self.git("rev-parse", f"{closed}^{{tree}}"))

    def test_something_of_its_own_that_it_took_back_holds_nothing(self):
        self.closed_here()
        self.git("switch", "-q", "main")
        self.put("hotfix.js", "x\n")
        self.commit("a fix made here")
        self.git("revert", "--no-edit", "HEAD")
        self.git("switch", "-q", "dev")
        self.flow("--keep")
        self.assertKept()

    def test_a_version_undone_in_stable_is_not_put_back_over_it(self):
        self.squashed()
        self.git("switch", "-q", "main")
        self.git("revert", "--no-edit", "HEAD")
        was = self.main()
        self.git("switch", "-q", "dev")
        self.next_closed()
        self.assertIn("nada é forçado", self.flow("--keep", ok=False))
        self.assertEqual(self.main(), was)

    def test_a_version_below_the_one_main_was_born_with_is_still_asked_for(self):
        self.git("switch", "-q", "main")
        self.put("VERSION", "1.0.0\n")
        self.start = self.commit("born at 1.0.0")
        self.git("switch", "-q", "dev")
        self.git("merge", "-q", "--ff-only", "main")
        self.closed_here()
        self.assertEqual(self.step()["kind"], "keep")
        self.flow("--keep")
        self.assertKept()
        self.assertNotEqual(self.step()["kind"], "keep")

    def test_git_that_refuses_to_move_the_branch_leaves_no_tag(self):
        self.closed_here()
        (self.dir / ".git/refs/heads/main.lock").write_bytes(b"")
        self.assertNothingWritten("nada foi gravado")

    def test_a_worktree_whose_folder_is_gone_holds_no_branch(self):
        self.closed_here()
        other = self.dir / "other"
        self.git("worktree", "add", "-q", str(other), "main")
        shutil.rmtree(other)
        self.flow("--keep")
        self.assertKept()

    def test_one_locked_is_of_a_disk_that_comes_back(self):
        self.closed_here()
        other = self.dir / "other"
        self.git("worktree", "add", "-q", str(other), "main")
        self.git("worktree", "lock", str(other))
        shutil.rmtree(other)
        self.assertNothingWritten("está aberta em")


class NothingTwice(Kept):
    def test_again_writes_nothing(self):
        self.closed_here()
        self.flow("--keep")
        was = (self.main(), self.git("rev-parse", "v0.1.0"))
        self.assertIn("Nada a guardar", self.flow("--keep"))
        self.assertEqual((self.main(), self.git("rev-parse", "v0.1.0")), was)

    def test_done_by_hand_it_is_kept_with_a_tag_or_not(self):
        self.closed_here()
        for how in (["merge", "-q", "--no-ff", "-m", "by hand", "dev"], ["merge", "-q", "--ff-only", "dev"], ["merge", "-q", "--squash", "dev"]):
            with self.subTest(how):
                self.git("switch", "-q", "main")
                self.git("reset", "-q", "--hard", self.start)
                self.git(*how)
                if "--squash" in how:
                    self.commit("squashed")
                self.git("switch", "-q", "dev")
                self.assertNotEqual(self.step()["kind"], "keep")
                self.assertIn("Nada a guardar", self.flow("--keep"))
                self.assertEqual(self.git("tag"), "", "a tag nobody made is asked for by nobody")

    def test_a_tag_that_exists_is_never_moved(self):
        self.closed_here()
        self.git("tag", "v0.1.0", self.closed)
        self.flow("--keep")
        self.assertEqual(self.git("rev-parse", "v0.1.0"), self.closed)
        self.assertEqual(self.git("rev-parse", "main"), self.closed)

    def test_a_tag_of_something_else_stops_it(self):
        self.closed_here()
        self.git("tag", "v0.1.0", self.start)
        self.assertIn("já é o nome de outra coisa", self.flow("--keep", ok=False))
        self.assertEqual((self.main(), self.git("rev-parse", "v0.1.0")), (self.start, self.start))

    def test_a_first_version_equal_to_the_one_main_was_born_with_is_still_asked_for(self):
        """The version alone does not say it is kept: `main` may have been born with that number."""
        self.git("switch", "-q", "main")
        self.put("VERSION", "0.1.0\n")
        self.start = self.commit("born at 0.1.0")
        self.git("switch", "-q", "dev")
        self.git("merge", "-q", "--ff-only", "main")
        self.closed_here()
        self.assertEqual(self.step()["kind"], "keep")


class WithARemote(Kept):
    def setUp(self):
        super().setUp()
        self.git("remote", "add", "origin", "https://example.invalid/x.git")
        self.git("update-ref", "refs/remotes/origin/main", self.start)

    def test_the_step_is_the_one_command_of_the_author_and_nothing_is_written(self):
        self.closed_here()
        step = self.step()
        self.assertEqual((step["run"], step["stop"], step["kind"]), (None, True, "keep"))
        self.assertIn("`/release --close --act merge`", step["why"])
        self.assertIn("/release --close --act merge", self.flow("--next"))
        self.assertIn(self.closed[:7], self.flow("--keep"))
        self.assertEqual((self.main(), self.git("tag")), (self.start, ""))

    def test_merged_there_it_is_kept_though_the_branch_here_is_behind(self):
        self.closed_here()
        self.git("update-ref", "refs/remotes/origin/main", self.closed)
        self.assertNotEqual(self.step()["kind"], "keep")

    def test_who_never_programmed_reads_no_word_of_git_and_one_request(self):
        self.built(explain="result")
        step = self.step()
        self.assertEqual(step["run"], "/release --close")
        self.assertNotRegex(step["why"] + step["explain"] + self.flow("--next"), NOT_FOR_WHO_NEVER_PROGRAMMED)
        self.close(explain="result")
        step = self.step()
        said = step["why"] + step["explain"] + step["where"] + self.flow("--next") + self.flow("--keep")
        self.assertNotRegex(said, NOT_FOR_WHO_NEVER_PROGRAMMED)
        self.assertIn("`/flow guarde a versão`", step["why"])


if __name__ == "__main__":
    unittest.main()
