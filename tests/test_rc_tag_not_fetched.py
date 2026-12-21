"""F111: the rc is a tag the author cut in the library. A checkout that reached that commit by `git pull origin dev`
has no tag of its own (git follows the tags only on a fetch with no branch named), and its hand test says nothing
of the rc it stands on (found by the hostile review of F111)."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_rc import Arcade, sh  # noqa: E402


class RcTagNotFetchedTest(Arcade):
    def test_a_checkout_pulled_to_the_commit_of_an_rc_gets_its_verdict(self):
        sha = self.rc(1)
        checkout = self.one / "addons" / "lib"
        sh(checkout, "git", "pull", "-q", "origin", "dev")  # as the author follows the library's dev in a game
        # the checkout stands on the commit the author tagged in the library, which the workspace names
        self.assertEqual(sh(checkout, "git", "rev-parse", "HEAD"), sha)
        self.assertEqual(sh(self.lib, "git", "tag", "--points-at", sha), "v0.3.0-rc1")
        out = self.notes(self.one)
        self.assertEqual(self.ledger(self.one)[-1].get("rcs"), {"lib": {"tag": "v0.3.0-rc1", "commit": sha, "ok": True}})
        self.assertIn("🧪 lib `v0.3.0-rc1`: ok", out)


if __name__ == "__main__":
    unittest.main()
