"""F113, found by its hostile review (promise): "A release is ready: close it when approved, else ask for the test,
else build the corrections the test asked" (`_release_step`), and `fix` holds "while there is work to build"
(`test_stage`). When the test that asked the correction is a prover's, and the library adopted the request as an
item of its plan, the automatic /flow stops at "a correção vai numa rc nova" and never builds it: a stop that is
not the author's (the hand test, publishing, the ideas)."""
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_rc  # noqa: E402
from test_rc import LIB_CHECKLIST, LIB_ROADMAP, sh  # noqa: E402


class TheCorrectionAProverAskedTest(test_rc.Arcade):
    def cfg(self, **more):
        path = self.lib / ".claude" / "flow.json"
        path.write_text(json.dumps({**json.loads(path.read_text()), **more}))

    def adopt(self):
        """The library adopts one:R1 as F2, a correction outside the release that waits for its test."""
        (self.lib / "docs" / "ROADMAP.md").write_text(LIB_ROADMAP + "| F2 | one:R1 the count is wrong past 99 | |\n")
        (self.lib / "docs" / "CHECKLIST.md").write_text(LIB_CHECKLIST + "| F2 | the count past 99 | | todo | |\n")
        sh(self.lib, "git", "commit", "-qam", "the plan: one:R1 is F2")

    def auto(self):
        return json.loads(self.flow(self.lib, "--auto"))

    def test_the_correction_of_the_authors_own_test_is_built(self):
        """The control: with the same plan, the notes typed in the library start the build."""
        self.cfg(mode="auto")
        self.adopt()
        self.flow(self.lib, "--notes", "0.3.0", "--fates", "entrou=1", "--kinds", "correção=1")
        step = self.auto()
        self.assertTrue((step["run"] or "").startswith("/feature"), step)

    def test_the_correction_a_prover_asked_is_built(self):
        self.cfg(mode="auto", provers=["one"])
        self.rc(1)
        self.move(self.one, "v0.3.0-rc1")
        self.notes(self.one, "--asked", "R1")
        self.adopt()
        inbox = self.flow(self.lib, "--inbox")
        self.assertIn("F2", next(l for l in inbox.splitlines() if "one:R1" in l), "the request is adopted as F2")
        step = self.auto()
        self.assertTrue((step["run"] or "").startswith("/feature"), step)


if __name__ == "__main__":
    unittest.main()
