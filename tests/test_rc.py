"""P59: the rc of a library is proven by who uses it. An invented workspace, the Arcade: a library and two games
that check it out. Flow never cuts an rc: it reads the tags `v<version>-rc<n>` the author cut."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "skills" / "flow" / "scripts" / "flow.py"

LIB_ROADMAP = """# Roadmap

| Release | Packs | What |
|---|---|---|
| Next | P1 | open |

| Id | Pack | Features | Release |
|---|---|---|---|
| P1 | Base | F1 | Next |

| Id | Item | Release |
|---|---|---|
| T1 | the hand test | |
| F1 | read a count | |
"""
LIB_CHECKLIST = "| Id | Feature | Depends | State | Proof |\n|---|---|---|---|---|\n| T1 | hand test | | todo | |\n| F1 | read | | dev | |\n"

GAME_ROADMAP = """# Roadmap

| Id | Item | Release |
|---|---|---|
| G1 | the first screen | |

## Requests

| Id | To | Request | Waits | State |
|---|---|---|---|---|
| R1 | lib | the count is wrong past 99 | G1 | |
| R2 | lib | an old one | | done |
"""


def sh(cwd, *args):
    return subprocess.run(args, cwd=cwd, check=True, capture_output=True, text=True).stdout.strip()


class Arcade(unittest.TestCase):
    """The library at 0.3.0 on `dev`, and two games with a checkout of it in `addons/lib`."""

    def setUp(self):
        sys.path.insert(0, str(SCRIPT.parent))
        from sources import lang
        lang.use("pt")  # these tests read the Portuguese of Flow (T80)
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name).resolve()
        self.lib, self.one, self.two = self.dir / "lib", self.dir / "games" / "one", self.dir / "games" / "two"
        (self.dir / ".claude").mkdir()
        (self.dir / ".claude" / "flow-workspace.json").write_text(json.dumps(
            {"title": "Arcade", "home": "lib", "projects": {"lib": "lib", "one": "games/one", "two": "games/two"}}))
        self.write(self.lib, {"title": "Lib", "ids": "FT", "hand_proof": ["T1"], "ship": "direct",
                              "branches": {"integration": "dev", "stable": "main", "feature": "feature/"}},
                   LIB_ROADMAP, LIB_CHECKLIST, "0.3.0")
        for args in (["init", "-q", "-b", "main"], ["config", "user.email", "t@example.com"],
                     ["config", "user.name", "t"], ["config", "core.autocrlf", "false"], ["add", "-A"],
                     ["commit", "-qm", "base"], ["switch", "-qc", "dev"]):
            sh(self.lib, "git", *args)
        for game, title in ((self.one, "One"), (self.two, "Two")):
            self.write(game, {"title": title, "ids": "G", "uses": {"lib": "addons/lib"}}, GAME_ROADMAP,
                       "| Id | Feature | State |\n|---|---|---|\n", "0.1.0")
            sh(game, "git", "clone", "-q", str(self.lib), "addons/lib")

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, home, cfg, roadmap, checklist, version):
        (home / ".claude").mkdir(parents=True)
        (home / "docs").mkdir()
        (home / ".claude" / "flow.json").write_text(json.dumps({"version": "VERSION", "language": "pt", **cfg}))
        (home / "docs" / "ROADMAP.md").write_text(roadmap)
        (home / "docs" / "CHECKLIST.md").write_text(checklist)
        (home / "VERSION").write_text(version + "\n")
        (home / ".gitignore").write_text(".claude/flow-ledger.jsonl\n")

    def flow(self, cwd, *args, ok=True):
        out = subprocess.run([sys.executable, str(SCRIPT), *args], cwd=cwd, capture_output=True, text=True,
                             encoding="utf-8")
        if ok:
            self.assertEqual(out.returncode, 0, out.stderr)
        return out.stdout if ok else out

    def commit(self, name="x"):
        (self.lib / f"{name}.txt").write_text(name)
        sh(self.lib, "git", "add", "-A")
        sh(self.lib, "git", "commit", "-qm", name)
        return sh(self.lib, "git", "rev-parse", "HEAD")

    def rc(self, n, version="0.3.0"):
        """The author cuts an rc on a new commit of the library's dev."""
        sha = self.commit(f"rc{n}")
        sh(self.lib, "git", "tag", f"v{version}-rc{n}")
        return sha

    def move(self, game, ref):
        sh(game / "addons" / "lib", "git", "fetch", "-q", "--tags", "origin")
        sh(game / "addons" / "lib", "git", "-c", "advice.detachedHead=false", "checkout", "-q", ref)

    def notes(self, game, *more, ok=True):
        return self.flow(game, "--notes", "0.1.0", "--fates", "aprovou=1", *more, ok=ok)

    def ledger(self, home):
        path = home / ".claude" / "flow-ledger.jsonl"
        return [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines()] if path.is_file() else []


class VerdictTest(Arcade):
    """F111: the triage of a project records the verdict of each library it uses at an rc."""

    def test_the_notes_of_a_project_say_ok_for_a_library_at_an_rc(self):
        sha = self.rc(1)
        self.move(self.one, "v0.3.0-rc1")
        out = self.notes(self.one)
        self.assertEqual(self.ledger(self.one)[-1]["rcs"], {"lib": {"tag": "v0.3.0-rc1", "commit": sha, "ok": True}})
        self.assertIn("🧪 lib `v0.3.0-rc1`: ok", out)

    def test_a_request_the_triage_opened_is_the_verdict_of_its_library(self):
        sha = self.rc(1)
        self.move(self.one, "v0.3.0-rc1")
        out = self.notes(self.one, "--asked", "R1")
        self.assertEqual(self.ledger(self.one)[-1]["rcs"],
                         {"lib": {"tag": "v0.3.0-rc1", "commit": sha, "ok": False, "requests": ["R1"]}})
        self.assertIn("🧪 lib `v0.3.0-rc1`: pediu R1", out)

    def test_two_rcs_of_one_version_are_told_apart(self):
        self.rc(1)
        self.move(self.one, "v0.3.0-rc1")
        self.notes(self.one)
        self.rc(2)
        self.move(self.one, "v0.3.0-rc2")
        self.notes(self.one)
        self.assertEqual([l["rcs"]["lib"]["tag"] for l in self.ledger(self.one)], ["v0.3.0-rc1", "v0.3.0-rc2"])

    def test_the_newest_rc_on_a_commit_is_the_one_tested(self):
        self.rc(9)
        sh(self.lib, "git", "tag", "v0.3.0-rc10")
        self.move(self.one, "v0.3.0-rc9")
        self.notes(self.one)
        self.assertEqual(self.ledger(self.one)[-1]["rcs"]["lib"]["tag"], "v0.3.0-rc10")

    def test_a_library_at_no_rc_gets_no_verdict(self):
        self.notes(self.one)
        self.assertNotIn("rcs", self.ledger(self.one)[-1])
        self.assertNotIn("🧪", self.notes(self.one))

    def test_a_library_at_its_final_gets_no_verdict(self):
        self.rc(1)
        sh(self.lib, "git", "tag", "v0.3.0")
        self.move(self.one, "v0.3.0")
        self.notes(self.one)
        self.assertNotIn("rcs", self.ledger(self.one)[-1])

    def test_a_request_the_plan_does_not_have_open_is_refused_and_nothing_is_written(self):
        self.rc(1)
        self.move(self.one, "v0.3.0-rc1")
        for asked in ("R9", "R2", "R1,R9"):
            out = self.notes(self.one, "--asked", asked, ok=False)
            self.assertNotEqual(out.returncode, 0, asked)
            self.assertIn("nothing written", out.stderr)
        self.assertEqual(self.ledger(self.one), [])

    def test_a_folder_of_uses_that_is_no_checkout_gets_no_verdict(self):
        """A copy of the library inside the game's own repo has no tag of its own: the game's tags say nothing of it."""
        cfg = self.one / ".claude" / "flow.json"
        cfg.write_text(json.dumps({**json.loads(cfg.read_text()), "uses": {"lib": "vendor/lib"}}))
        (self.one / "vendor" / "lib").mkdir(parents=True)
        (self.one / "vendor" / "lib" / "a.txt").write_text("a")
        for args in (["init", "-q", "-b", "main"], ["config", "user.email", "t@example.com"],
                     ["config", "user.name", "t"], ["add", "vendor", "docs"], ["commit", "-qm", "base"],
                     ["tag", "v0.1.0-rc1"]):
            sh(self.one, "git", *args)
        self.notes(self.one)
        self.assertNotIn("rcs", self.ledger(self.one)[-1])


class FinalTest(Arcade):
    """F114: the final cut on the commit of the rc is in use where the rc is, with no new step in the game."""

    def setUp(self):
        super().setUp()
        road = self.lib / "docs" / "ROADMAP.md"
        road.write_text(road.read_text() + "| F2 | the count past 99 (one:R1) | 0.3.0 |\n")

    def request(self):
        return json.loads(self.flow(self.one, "--requests", "--json"))[0]

    def test_the_final_on_the_commit_of_the_rc_is_in_use_where_the_rc_is(self):
        self.rc(1)
        self.move(self.one, "v0.3.0-rc1")
        self.assertEqual(self.request()["status"], "delivered")
        sh(self.lib, "git", "tag", "v0.3.0")  # the author cuts the final on the rc; the game fetches nothing
        row = self.request()
        self.assertEqual(row["status"], "in use")
        self.assertIn("feche o pedido", row["note"])

    def test_a_final_on_a_later_commit_still_asks_for_the_update(self):
        self.rc(1)
        self.move(self.one, "v0.3.0-rc1")
        self.commit("one more fix")
        sh(self.lib, "git", "tag", "v0.3.0")
        row = self.request()
        self.assertEqual(row["status"], "delivered")
        self.assertIn("atualize", row["note"])

    def test_a_checkout_past_the_final_is_in_use_too(self):
        self.rc(1)
        sh(self.lib, "git", "tag", "v0.3.0")
        self.commit("the next thing")
        sh(self.one / "addons" / "lib", "git", "fetch", "-q", "--no-tags", "origin")  # the commits, not the tags
        sh(self.one / "addons" / "lib", "git", "-c", "advice.detachedHead=false", "checkout", "-q", "origin/dev")
        self.assertEqual(self.request()["status"], "in use")


class ProofTest(Arcade):
    """F112: the workspace and the inbox of a library show its rc being proven, per project that uses it: moved,
    tested, ok. All of it read, nothing typed."""

    def row(self, out, title):
        return next(line for line in out.splitlines() if line.startswith(f"| {title} |"))

    def test_the_inbox_of_a_library_shows_who_moved_tested_and_said_ok(self):
        self.rc(1)
        self.rc(2)
        self.move(self.one, "v0.3.0-rc2")
        self.move(self.two, "v0.3.0-rc1")
        out = self.flow(self.lib, "--inbox")
        self.assertIn("🧪 lib `v0.3.0-rc2` em prova · 0 de 2 ok", out)
        self.assertEqual(self.row(out, "One"), "| One | ✅ | ⏳ |  |")
        self.assertEqual(self.row(out, "Two"), "| Two | ⏳ `v0.3.0-rc1` |  |  |")
        self.notes(self.one)
        out = self.flow(self.lib, "--inbox")
        self.assertIn("· 1 de 2 ok", out)
        self.assertEqual(self.row(out, "One"), "| One | ✅ | ✅ v0.1.0 | ✅ ok |")

    def test_a_request_opened_by_the_test_is_the_verdict_shown(self):
        self.rc(1)
        self.move(self.one, "v0.3.0-rc1")
        self.notes(self.one, "--asked", "R1")
        self.assertEqual(self.row(self.flow(self.lib, "--inbox"), "One"), "| One | ✅ | ✅ v0.1.0 | 🔴 pediu one:R1 |")

    def test_the_test_of_an_older_rc_says_nothing_of_the_new_one(self):
        self.rc(1)
        self.move(self.one, "v0.3.0-rc1")
        self.notes(self.one)
        self.rc(2)
        self.assertEqual(self.row(self.flow(self.lib, "--inbox"), "One"), "| One | ⏳ `v0.3.0-rc1` |  |  |")

    def test_the_last_test_of_an_rc_is_the_one_that_counts(self):
        self.rc(1)
        self.move(self.one, "v0.3.0-rc1")
        self.notes(self.one)
        self.notes(self.one, "--asked", "R1")
        self.assertIn("🔴 pediu one:R1", self.flow(self.lib, "--inbox"))

    def test_a_checkout_that_left_the_rc_keeps_its_test(self):
        self.rc(1)
        self.move(self.one, "v0.3.0-rc1")
        self.notes(self.one)
        self.move(self.one, "main")
        self.assertRegex(self.row(self.flow(self.lib, "--inbox"), "One"), r"^\| One \| ⏳ `[0-9a-f]{7}` \| ✅ v0\.1\.0 \| ✅ ok \|$")

    def test_with_the_final_cut_nothing_is_in_proof(self):
        self.rc(1)
        sh(self.lib, "git", "tag", "v0.3.0")
        self.assertNotIn("em prova", self.flow(self.lib, "--inbox"))
        self.assertNotIn("em prova", self.flow(self.dir, "--workspace"))

    def test_with_no_rc_nothing_is_in_proof(self):
        self.assertNotIn("em prova", self.flow(self.lib, "--inbox"))
        self.assertNotIn("em prova", self.flow(self.lib))

    def test_the_workspace_shows_the_proof_of_each_library_under_its_table(self):
        self.rc(1)
        self.move(self.one, "v0.3.0-rc1")
        self.notes(self.one)
        out = self.flow(self.dir, "--workspace")
        self.assertIn("🧪 lib `v0.3.0-rc1` em prova · 1 de 2 ok", out)
        self.assertEqual(self.row(out, "One"), "| One | ✅ | ✅ v0.1.0 | ✅ ok |")
        self.assertLess(out.index("| lib | Lib |"), out.index("🧪 lib"))

    def test_the_header_of_the_library_says_how_the_proof_goes(self):
        self.rc(1)
        self.move(self.one, "v0.3.0-rc1")
        self.notes(self.one)
        self.assertIn("- 🧪 `v0.3.0-rc1` em prova: 1 de 2 ok", self.flow(self.lib))
        self.assertNotIn("em prova", self.flow(self.one))

    def test_a_game_that_does_not_use_the_library_is_no_row(self):
        cfg = self.two / ".claude" / "flow.json"
        cfg.write_text(json.dumps({**json.loads(cfg.read_text()), "uses": {}}))
        self.rc(1)
        out = self.flow(self.lib, "--inbox")
        self.assertIn("0 de 1 ok", out)
        self.assertNotIn("\n| Two |", out)


class ProverTest(Arcade):
    """F113: the gate G4 of a library takes, as its hand test, the ok of the projects it names as provers."""

    def provers(self, *names):
        cfg = self.lib / ".claude" / "flow.json"
        cfg.write_text(json.dumps({**json.loads(cfg.read_text()), "provers": list(names)}))

    def proven(self, game, n=1):
        self.move(game, f"v0.3.0-rc{n}")
        self.notes(game)

    def next(self):
        return self.flow(self.lib, "--next")

    def test_the_ok_of_the_prover_closes_the_hand_test_of_the_library(self):
        self.provers("one")
        self.rc(1)
        self.move(self.one, "v0.3.0-rc1")
        before = self.next()
        self.assertNotIn("/release --close", before)
        self.assertIn("`v0.3.0-rc1` espera a prova de one", before)
        self.notes(self.one)
        after = self.next()
        self.assertIn("`/release --close`", after)
        self.assertIn("`v0.3.0-rc1` foi provada por one", after)

    def test_with_no_prover_named_the_ok_of_a_game_closes_nothing(self):
        self.rc(1)
        self.proven(self.one)
        self.assertTrue(self.next().startswith("👉 teste a build de `dev` e mande `/test-notes`"), self.next())

    def test_a_request_of_the_prover_holds_the_release(self):
        self.provers("one")
        self.rc(1)
        self.move(self.one, "v0.3.0-rc1")
        self.notes(self.one, "--asked", "R1")
        self.assertNotIn("/release --close", self.next())

    def test_the_ok_of_an_older_rc_closes_nothing(self):
        self.provers("one")
        self.rc(1)
        self.proven(self.one)
        self.rc(2)
        out = self.next()
        self.assertNotIn("/release --close", out)
        self.assertIn("`v0.3.0-rc2` espera a prova de one", out)

    def test_code_changed_after_the_rc_asks_for_a_new_rc(self):
        self.provers("one")
        self.rc(1)
        self.proven(self.one)
        self.commit("a fix after the rc")
        out = self.next()
        self.assertNotIn("/release --close", out)
        self.assertIn("mudou depois de `v0.3.0-rc1`", out)

    def test_the_plan_changed_after_the_rc_keeps_the_proof(self):
        self.provers("one")
        self.rc(1)
        self.proven(self.one)
        for doc in ("ROADMAP.md", "CHECKLIST.md"):
            with (self.lib / "docs" / doc).open("a") as f:
                f.write("\n")
        sh(self.lib, "git", "commit", "-qam", "the plan")
        self.assertIn("`/release --close`", self.next())

    def test_the_prover_named_after_the_rc_was_cut_keeps_the_proof(self):
        """Flow's own files (`.claude/`) are not what a prover tests: naming the prover is no new code."""
        self.rc(1)
        self.proven(self.one)
        self.provers("one")
        sh(self.lib, "git", "commit", "-qam", "flow.json names the prover")
        self.assertIn("`v0.3.0-rc1` foi provada por one", self.next())

    def test_every_prover_named_has_to_say_ok(self):
        self.provers("one", "two")
        self.rc(1)
        self.proven(self.one)
        out = self.next()
        self.assertNotIn("/release --close", out)
        self.assertIn("espera a prova de two", out)
        self.proven(self.two)
        self.assertIn("foi provada por one, two", self.next())

    def test_an_rc_of_another_version_proves_nothing(self):
        self.provers("one")
        self.rc(1, version="0.2.9")
        self.move(self.one, "v0.2.9-rc1")
        self.notes(self.one)
        out = self.next()
        self.assertNotIn("/release --close", out)
        self.assertIn("v0.3.0-rc1", out)  # the rc the author is told to cut

    def test_the_final_cut_on_the_proven_rc_keeps_the_proof(self):
        """The author may cut the final on the commit of the rc before closing here: the proof is still of that rc."""
        self.provers("one")
        self.rc(1)
        self.proven(self.one)
        sh(self.lib, "git", "tag", "v0.3.0")
        self.assertIn("`v0.3.0-rc1` foi provada por one", self.next())

    def test_an_rc_of_a_later_version_does_not_hide_the_one_of_this_version(self):
        self.provers("one")
        self.rc(1)
        self.proven(self.one)
        sh(self.lib, "git", "tag", "v0.4.0-rc1", "main")  # a leftover of another line
        self.assertIn("`v0.3.0-rc1` foi provada por one", self.next())

    def test_a_prover_that_does_not_use_the_library_is_wrong_and_proves_nothing(self):
        self.provers("ghost")
        self.rc(1)
        self.proven(self.one)
        self.assertNotIn("/release --close", self.next())
        self.assertIn("🔴 `provers: ghost`", self.flow(self.lib))

    def test_the_test_of_the_library_itself_still_closes_it(self):
        self.provers("one")
        self.flow(self.lib, "--notes", "0.3.0", "--fates", "aprovou=1")
        out = self.next()
        self.assertIn("`/release --close`", out)
        self.assertIn("o teste da v0.3.0 aprovou", out)

    def test_the_automatic_flow_closes_on_the_proof_and_waits_without_it(self):
        self.provers("one")
        cfg = self.lib / ".claude" / "flow.json"
        cfg.write_text(json.dumps({**json.loads(cfg.read_text()), "mode": "auto"}))
        self.rc(1)
        self.move(self.one, "v0.3.0-rc1")
        step = json.loads(self.flow(self.lib, "--auto"))
        self.assertIsNone(step["run"])
        self.assertIn("espera a prova de one", step["why"])
        self.notes(self.one)
        self.assertEqual(json.loads(self.flow(self.lib, "--auto"))["run"], "/release --close")

    def test_the_prover_is_marked_in_the_proof(self):
        self.provers("one")
        self.rc(1)
        out = self.flow(self.lib, "--inbox")
        self.assertIn("| One · provador |", out)
        self.assertIn("| Two |", out)

    def test_the_ok_of_the_provers_lets_a_small_idea_go(self):
        """F258: an idea holds no release, whoever approves it."""
        road, check = self.lib / "docs/ROADMAP.md", self.lib / "docs/CHECKLIST.md"
        self.provers("one")
        road.write_text(road.read_text().replace("| F1 | Next |", "| F1, F2, F3 | Next |") + "| F2 | a fix | |\n| F3 | a sound | |\n")
        check.write_text(check.read_text() + "| F2 | fix | | todo | |\n| F3 | sound | | todo | |\n")
        self.flow(self.lib, "--notes", "0.3.0", "--fates", "entrou=2", "--kinds", "correção=1,expansão=1", "--round", "F2", "--ideas", "F3")
        check.write_text(check.read_text().replace("| F2 | fix | | todo", "| F2 | fix | | dev"))
        (self.lib / "VERSION").write_text("0.3.1\n")
        self.rc(1, "0.3.1")
        self.move(self.one, "v0.3.1-rc1")
        self.assertNotIn("/release --close", self.flow(self.lib, "--next"))
        self.notes(self.one)
        said = self.flow(self.lib, "--next")
        self.assertIn("/release --close", said)
        self.assertIn("F3 fica para o próximo plano", said)


class MoveTest(Arcade):
    """F115: one open item per library moves the project to it. A new rc enters the item that is still open."""

    def items(self, *rows):
        road = self.one / "docs" / "ROADMAP.md"
        road.write_text(road.read_text().replace("| G1 | the first screen | |\n",
                                                 "| G1 | the first screen | |\n" + "".join(r + "\n" for r in rows)))

    def test_a_new_rc_is_said_on_the_open_item_of_moving(self):
        self.items("| G2 | move to lib@v0.3.0-rc1 | |")
        self.rc(1)
        self.assertNotIn("📦 lib", self.flow(self.one))
        self.rc(2)
        self.assertIn("- 📦 lib soltou `v0.3.0-rc2`: G2 ainda diz `v0.3.0-rc1`", self.flow(self.one))

    def test_the_final_of_the_library_is_newer_than_its_rc(self):
        self.items("| G2 | move to lib@v0.3.0-rc1 | |")
        self.rc(1)
        sh(self.lib, "git", "tag", "v0.3.0")
        self.assertIn("- 📦 lib soltou `v0.3.0`: G2 ainda diz `v0.3.0-rc1`", self.flow(self.one))

    def test_two_open_items_that_move_to_one_library_are_a_problem_of_the_plan(self):
        self.items("| G2 | move to lib@v0.3.0-rc1 | |", "| G3 | move to lib@v0.3.0-rc2 | |")
        out = self.flow(self.one)
        self.assertIn("🔴 G2 e G3 movem para `lib`", out)

    def test_an_item_already_done_and_a_new_one_are_no_problem(self):
        self.items("| G2 | move to lib@v0.3.0-rc1 | 0.1.0 |", "| G3 | move to lib@v0.3.0-rc2 | |")
        self.rc(1)
        self.rc(2)
        out = self.flow(self.one)
        self.assertNotIn("movem para", out)
        self.assertNotIn("📦 lib", out)

    def test_a_mark_of_something_the_project_does_not_use_is_no_move(self):
        self.items("| G2 | mail ana@v1.0.0 about lib | |", "| G3 | write to engine@v2.0.0-rc1 | |")
        self.rc(1)
        out = self.flow(self.one)
        self.assertNotIn("📦", out)
        self.assertNotIn("movem para", out)

    def test_a_library_with_no_tag_says_nothing(self):
        self.items("| G2 | move to lib@v0.3.0-rc1 | |")
        self.assertNotIn("📦 lib", self.flow(self.one))


if __name__ == "__main__":
    unittest.main()
