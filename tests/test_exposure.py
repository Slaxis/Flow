"""scripts/exposure.py (T71): how exposed the repo is, and the level that turns on. No test asks the network."""
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_locks  # noqa: E402  (it puts scripts/ in the path)
import exposure  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
QUIET = {"/repos/o/n": (200, {"stargazers_count": 0, "forks_count": 0}), "/repos/o/n/issues": (200, [])}


class ExposureTest(unittest.TestCase):
    serve = test_locks.AskedTest.serve

    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.ledger = Path(d.name) / "ledger.jsonl"

    def run_it(self, *args, answers=QUIET, code=0):
        api, self.seen = self.serve(answers)
        out = subprocess.run([sys.executable, str(REPO / "scripts" / "exposure.py"), "--api", api, "--repo", "o/n",
                              "--ledger", str(self.ledger), *args], capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(out.returncode, code, out.stderr)
        return out.stdout

    def lines(self):
        return [json.loads(l) for l in self.ledger.read_text(encoding="utf-8").splitlines()]

    def test_a_number_that_did_not_come_is_unknown_and_never_zero(self):
        out = self.run_it(answers={})
        self.assertIn("cloners ?, visitors ?, stars ?, forks ?, issues ?", out)
        self.assertIn("GitHub answered 404", out)
        self.assertEqual([self.lines()[0][n] for n in exposure.NUMBERS], [None] * 5)
        self.assertIn("cloners 0 (before ?)", self.run_it("--cloners", "0"))

    def test_each_trigger_names_its_level_and_the_items_it_frees(self):
        for args, level, items in ((["--cloners", "10"], 1, None), (["--cloners", "11"], 2, "F130"),
                                   (["--announce"], 2, "F130"), (["--stranger"], 2, "F130"),
                                   (["--cloners", "101"], 3, "F130, F131"), (["--publisher"], 3, "F130, F131")):
            out = self.run_it("--dry-run", *args)
            self.assertIn(f"\nlevel {level}\n", out, args)
            self.assertEqual("to build" in out, items is not None, args)
            if items:
                self.assertIn(f"to build, if not built yet: {items}\n", out)

    def test_a_level_once_on_stays_on_when_the_numbers_fall(self):
        self.run_it("--cloners", "11")
        out = self.run_it("--cloners", "0")
        self.assertIn("\nlevel 2\n", out)
        self.assertIn("never goes down by itself", out)
        self.assertEqual([l["level"] for l in self.lines()], [2, 2])

    def test_a_dry_run_writes_nothing(self):
        self.assertIn("nothing written", self.run_it("--dry-run", "--cloners", "11"))
        self.assertFalse(self.ledger.exists())

    def test_someone_who_came_is_shown_and_only_the_author_says_if_they_are_a_stranger(self):
        out = self.run_it(answers={**QUIET, "/repos/o/n": (200, {"stargazers_count": 1, "forks_count": 0})})
        self.assertIn("\nlevel 1\n", out)
        self.assertIn("--stranger", out)

    def test_an_issue_of_the_owner_is_not_of_someone_else(self):
        issues = [{"user": {"login": "O"}}, {"user": {"login": "other"}}, {"user": None}]
        self.assertIn("issues 2", self.run_it(answers={**QUIET, "/repos/o/n/issues": (200, issues)}))

    def test_no_login_is_sent_and_a_number_that_is_not_one_is_refused(self):
        self.run_it()
        self.assertEqual({login for _, login in self.seen}, {None})
        for bad in ("-1", "3.5", "many", ""):
            self.run_it(f"--cloners={bad}", code=2)
        self.assertEqual(len(self.lines()), 1)

    def test_the_line_of_the_exposure_changes_no_other_reading_of_the_ledger(self):
        with tempfile.TemporaryDirectory() as d:
            vila = Path(d) / "vila"
            shutil.copytree(REPO / "tests" / "example", vila)
            app = vila / "app"
            flow = lambda *a: subprocess.run([sys.executable, str(REPO / "skills/flow/scripts/flow.py"), *a], cwd=app,
                                             capture_output=True, text=True, encoding="utf-8").stdout
            asked = [[], ["--quadrant"], ["--energy"], ["--remedy"], ["--next"]]
            before = [flow(*a) for a in asked]
            self.assertTrue(all(before))
            self.ledger = app / ".claude" / "flow-ledger.jsonl"
            self.run_it("--cloners", "11")
            self.assertEqual([flow(*a) for a in asked], before)

    def test_a_ledger_saved_with_a_mark_in_front_keeps_its_first_line(self):
        self.ledger.write_text(json.dumps({"kind": "exposure", "level": 2}) + "\n", encoding="utf-8-sig")
        self.assertIn("\nlevel 2\n", self.run_it("--dry-run"))

    def test_the_owner_is_the_one_github_names_after_the_repo_moved(self):
        about = {"stargazers_count": 0, "forks_count": 0, "owner": {"login": "new"}}
        self.assertIn("issues 0", self.run_it(answers={"/repos/o/n": (200, about),
                                                       "/repos/o/n/issues": (200, [{"user": {"login": "new"}}])}))

    def test_the_levels_are_the_ones_of_the_decision(self):
        text = next((REPO / "docs" / "decisions").glob("0020-*.md")).read_text(encoding="utf-8")
        for level in exposure.LEVELS:
            row = next(l for l in text.splitlines() if l.startswith(f"| {level['level']} · {level['name']} |"))
            self.assertIn(f"more than {level['cloners_over']} people clone it in 14 days", row)
            self.assertTrue(row.endswith(f"| {', '.join(level['items'])} |"))
            self.assertTrue(set(level["said"]) <= set(exposure.SAID))


if __name__ == "__main__":
    unittest.main()
