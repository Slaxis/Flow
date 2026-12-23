"""Found by the hostile review of T70 (collision, accents): `\\w` in Python 3 is every letter of Unicode, so the check
of the name takes `josé/flow` for a repo of GitHub, where an owner or a name has only ASCII letters, digits, `-`, `_`
and `.`. The name is not refused: the address cannot be written (`UnicodeEncodeError`, a `ValueError`), nothing is
sent, and the three locks come as `?` with "GitHub did not answer", and 1 at the end, as if GitHub had been asked."""
import subprocess
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_locks  # noqa: E402
from test_locks import LOCKS, locks  # noqa: E402


class AnAccentedNameIsNoRepoNameTest(unittest.TestCase):
    serve = test_locks.AskedTest.serve

    def test_a_name_with_an_accent_is_refused_before_anything_is_asked(self):
        api, seen = self.serve({})
        out = subprocess.run([sys.executable, str(LOCKS), "--api", api, "--repo", "josé/flow"], capture_output=True,
                             text=True, encoding="utf-8", errors="replace")
        self.assertEqual((out.returncode, seen), (2, []), out.stdout)

    def test_a_remote_with_an_accent_is_no_github_repo(self):
        self.assertIsNone(locks.repo_of("https://github.com/josé/flow.git"))


if __name__ == "__main__":
    unittest.main()
