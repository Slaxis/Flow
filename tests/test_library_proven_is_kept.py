"""F256, in a library proven by who uses it: what is kept is what approved it, the rc the provers said ok to, by the same rule that let the release close
(F113). The author's own notes that left a correction approve nothing, and the rc with the fix does."""
import json
import os
import sys
import unittest
from unittest import mock
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_rc  # noqa: E402


class TheRcIsKept(test_rc.Arcade):
    def setUp(self):
        super().setUp()
        cfg = self.lib / ".claude" / "flow.json"
        cfg.write_text(json.dumps({**json.loads(cfg.read_text()), "provers": ["one"], "git": True}))

    def close(self):
        road = self.lib / "docs/ROADMAP.md"
        road.write_text(road.read_text().replace("| Next | P1 |", "| 0.3.0 Next | P1 |").replace("| F1 | read a count | |", "| F1 | read a count | 0.3.0 |"))
        test_rc.sh(self.lib, "git", "commit", "-qam", "0.3.0 closed")
        return self.flow(self.lib, "--keep", ok=False)

    def rc_after(self, *notes, proven=True):
        self.rc(1)
        if notes:
            self.flow(self.lib, "--notes", "0.3.0", *notes)
        with mock.patch.dict(os.environ, {"GIT_COMMITTER_DATE": "2099-01-01T12:00:00+00:00"}):
            fixed = self.rc(2)  # cut after those notes
        if proven:
            self.move(self.one, "v0.3.0-rc2")
            self.notes(self.one)
            self.assertIn("`v0.3.0-rc2` foi provada por one", self.flow(self.lib, "--next"))
        return fixed

    def test_what_the_provers_said_ok_to_is_kept_whatever_the_library_noted_before(self):
        for notes in ((), ("--fates", "entrou=1", "--kinds", "correção=1"), ("--fates", "aprovou=1,entrou=1", "--kinds", "correção=1")):
            with self.subTest(notes):
                fixed = self.rc_after(*notes)
                out = self.close()
                self.assertEqual((out.returncode, out.stderr), (0, ""))
                self.assertEqual(test_rc.sh(self.lib, "git", "diff", "--name-only", fixed, "main", "--", ".", ":!.claude"), "docs/ROADMAP.md")
            self.tearDown()
            self.setUp()

    def test_an_rc_nobody_proved_is_not_what_was_tested(self):
        self.rc_after(proven=False)
        out = self.close()
        self.assertEqual(out.returncode, 1)
        self.assertEqual(test_rc.sh(self.lib, "git", "tag", "--list", "v0.3.0"), "")


if __name__ == "__main__":
    unittest.main()
