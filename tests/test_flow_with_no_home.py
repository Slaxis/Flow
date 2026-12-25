"""F134, from its hostile review: `flow.py` reads the home only to say what changed after an update. On a machine
that names no home folder (a container with a user of its own number, a service), every command still runs: before
F134 `flow.py` needed no home."""
import os
import subprocess
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_flow  # noqa: E402

HOME_NAMES = ("USERPROFILE", "HOME", "HOMEPATH", "HOMEDRIVE")


class FlowWithNoHomeTest(test_flow.FlowTest):
    def test_hostile_every_command_runs_on_a_machine_that_names_no_home(self):
        env = {k: v for k, v in os.environ.items() if k.upper() not in HOME_NAMES}
        for args in ([], ["--next"], ["--auto"], ["--preset", "indie"]):
            out = subprocess.run([sys.executable, str(test_flow.SCRIPT), *args], cwd=self.dir, capture_output=True,
                                 text=True, encoding="utf-8", env=env)
            self.assertEqual((out.returncode, out.stderr), (0, ""), args)


def load_tests(loader, tests, pattern):
    return unittest.TestSuite([FlowWithNoHomeTest("test_hostile_every_command_runs_on_a_machine_that_names_no_home")])
