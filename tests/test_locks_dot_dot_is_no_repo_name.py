"""Found by the hostile review of T70 (collision, the separator inside the value): `.` is a letter of a name for the
check of `--repo` (`[\\w.-]+/[\\w.-]+`), so `..`, which in a path is the folder above, passes as an owner or as a
name. `test_a_name_that_is_not_a_repo_is_refused_before_anything_is_asked` refuses `o/n/../../x`; `../x` (a folder
typed where a repo was asked) and `o/..` leave `/repos/` the same way, and are asked."""
import subprocess
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_locks  # noqa: E402
from test_locks import LOCKS  # noqa: E402


class DotDotIsNoRepoNameTest(unittest.TestCase):
    serve = test_locks.AskedTest.serve

    def test_two_dots_as_the_owner_or_as_the_name_are_refused_before_anything_is_asked(self):
        for repo in ("../x", "o/..", "../.."):
            api, seen = self.serve({})
            out = subprocess.run([sys.executable, str(LOCKS), "--api", api, "--repo", repo], capture_output=True,
                                 text=True, encoding="utf-8")
            self.assertEqual((out.returncode, seen), (2, []), repo)


if __name__ == "__main__":
    unittest.main()
