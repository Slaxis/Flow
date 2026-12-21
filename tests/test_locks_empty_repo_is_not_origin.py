"""Found by the hostile review of T70 (collision, empty): `--repo ""` (a variable of the shell that is not set:
`--repo "$REPO"`) is read as no `--repo` at all, so the locks of `origin` are asked and said, with 0 when they are on,
as the answer about the repo that was meant. No line of the output names the repo that was asked. An empty name is
"a name that is not a repo", refused before anything is asked."""
import subprocess
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_locks  # noqa: E402
from test_locks import LOCKS, MAIN, REPO, TAGS, locks  # noqa: E402

ORIGIN = locks.repo_of(subprocess.run(["git", "-C", str(REPO), "remote", "get-url", "origin"], capture_output=True,
                                      text=True).stdout)


@unittest.skipUnless(ORIGIN, "this folder has no `origin` on GitHub to be taken for the empty name")
class AnEmptyRepoIsNotOriginTest(unittest.TestCase):
    serve = test_locks.AskedTest.serve

    def test_an_empty_name_is_refused_and_origin_is_not_asked_in_its_place(self):
        api, seen = self.serve({f"/repos/{ORIGIN}/rules/branches/main": (200, test_locks.ON_MAIN),
                                f"/repos/{ORIGIN}/rulesets": (200, [MAIN, TAGS]),
                                f"/repos/{ORIGIN}/private-vulnerability-reporting": (200, {"enabled": True})})
        out = subprocess.run([sys.executable, str(LOCKS), "--api", api, "--repo", ""], capture_output=True,
                             text=True, encoding="utf-8")
        self.assertEqual((out.returncode, seen), (2, []), out.stdout)


if __name__ == "__main__":
    unittest.main()
