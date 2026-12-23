"""Found by the hostile review of T70 (collision, accents): `locks.py` prints the names of the rulesets, which are
text from GitHub, in whatever encoding its output has; `flow.py`, `build.py`, `targets.py` and `canon_stats.py` set
theirs to UTF-8 first. Through a pipe on Windows (cp1252: how an agent or a script runs it) a ruleset named `🔒 main`
ends the command in a traceback (`UnicodeEncodeError`) with no lock said and 1 at the end, every lock being on; one
named `proteção` comes out in cp1252, which `run_locks` of `test_locks.py`, reading UTF-8, cannot read."""
import os
import subprocess
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_locks  # noqa: E402
from test_locks import LOCKS, MAIN, TAGS  # noqa: E402


class ARulesetNameOutsideThePipeEncodingTest(unittest.TestCase):
    serve = test_locks.AskedTest.serve

    def asked(self, name):
        api, _ = self.serve({"/repos/o/n/rules/branches/main": (200, test_locks.ON_MAIN),
                             "/repos/o/n/rulesets": (200, [MAIN, {**TAGS, "name": name}]),
                             "/repos/o/n/private-vulnerability-reporting": (200, {"enabled": True})})
        # cp1252 is what a pipe gives on Windows; it is set so that the test says the same on the three systems
        out = subprocess.run([sys.executable, str(LOCKS), "--api", api, "--repo", "o/n"], capture_output=True,
                             env=dict(os.environ, PYTHONIOENCODING="cp1252"))
        return out.returncode, out.stdout.decode("utf-8", "replace"), out.stderr.decode("utf-8", "replace")

    def test_every_lock_on_ends_with_0_whatever_the_name_of_the_ruleset(self):
        code, stdout, stderr = self.asked("🔒 main")
        self.assertEqual((code, stderr), (0, ""))
        self.assertEqual([line[:2] for line in stdout.splitlines()], ["on", "on", "on"])

    def test_an_accented_name_is_printed_as_the_other_scripts_print(self):
        code, stdout, _ = self.asked("proteção")
        self.assertEqual(code, 0)
        self.assertIn("proteção", stdout)


if __name__ == "__main__":
    unittest.main()
