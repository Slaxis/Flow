"""F113, found by its hostile review (promise): "when `FLOW --next` says `foi provada por`, the hand test is theirs"
(release, --close, step 2): it is how `/release --close` knows the gate G4 of a library was passed by its provers.
In `mode: auto` (and `semi`) `--next` is the automatic step, whose words never say it: the skill finds no line of
the hand-test item and no `foi provada por`, and the release "waits for the author"."""
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_rc  # noqa: E402


class TheAutomaticNextOfAProvenLibraryTest(test_rc.Arcade):
    def prove(self, mode):
        cfg = self.lib / ".claude" / "flow.json"
        cfg.write_text(json.dumps({**json.loads(cfg.read_text()), "provers": ["one"], "mode": mode}))
        self.rc(1)
        self.move(self.one, "v0.3.0-rc1")
        self.notes(self.one)
        return self.flow(self.lib, "--next")

    def test_manual_says_who_proved_the_rc(self):
        self.assertIn("`v0.3.0-rc1` foi provada por one", self.prove("manual"))  # the control

    def test_auto_says_who_proved_the_rc(self):
        out = self.prove("auto")
        self.assertIn("/release --close", out)
        self.assertIn("foi provada por one", out)

    def test_semi_says_who_proved_the_rc(self):
        out = self.prove("semi")
        self.assertIn("/release --close", out)
        self.assertIn("foi provada por one", out)


if __name__ == "__main__":
    unittest.main()
