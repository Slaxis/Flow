"""F134: Flow updated itself, and whoever builds Flow runs the suite before typing a command of Flow (`/feature` does
it by itself). The tests of `flow.py` run its header with the home of who ran them: the header shows what changed to a
test, which reads nothing of it, and clears it. The first command of Flow no longer opens with it, and the tests that
compare two headers fail on that machine."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent


class SuiteSpendsWhatChangedTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(tmp.cleanup)
        home = Path(tmp.name).resolve() / "a home"
        self.state = home / ".claude" / "flow-update.json"
        self.state.parent.mkdir(parents=True)
        installed = (REPO / "skills" / "flow" / "VERSION").read_text(encoding="utf-8").strip()
        self.waiting = {"seen": installed, "checked": "2026-01-01", "changed": {"from": "0.15.0", "to": installed}}
        self.state.write_text(json.dumps(self.waiting), encoding="utf-8")
        self.env = {**os.environ, "USERPROFILE": str(home), "HOME": str(home)}  # the machine of who runs the suite

    def suite(self, name):
        return subprocess.run([sys.executable, "-m", "unittest", f"tests.test_flow.FlowTest.{name}"], cwd=REPO,
                              env=self.env, capture_output=True, text=True, encoding="utf-8", errors="replace")

    def test_a_test_of_the_header_leaves_what_changed_for_the_first_command_of_flow(self):
        run = self.suite("test_a_full_pile_shows_red_and_built_work_asks_for_a_pr")
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertEqual(json.loads(self.state.read_text(encoding="utf-8")), self.waiting,
                         "a test showed what changed to nobody, and cleared it")

    def test_the_tests_of_what_changed_pass_on_a_machine_where_an_update_waits(self):
        run = self.suite("test_after_an_update_the_first_header_opens_with_what_changed_and_the_second_does_not")
        self.assertEqual(run.returncode, 0, run.stderr[-1500:])


if __name__ == "__main__":
    unittest.main()
