"""F113, found by its hostile review (promise): "A request opened by a prover's test holds the release; notes typed
in the library itself still count as they always did" (contract, section 10), and G4 is "an approval and no
correction left". `approved` is one or the other: a correction the author typed in the library is closed over by
the ok of a prover, and a request of a prover is closed over by the author's own approval."""
import json
import os
import sys
import unittest
from unittest import mock
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_rc  # noqa: E402


class TheNotesOfTheLibraryAndTheProverTest(test_rc.Arcade):
    def setUp(self):
        super().setUp()
        cfg = self.lib / ".claude" / "flow.json"
        cfg.write_text(json.dumps({**json.loads(cfg.read_text()), "provers": ["one"]}))
        self.rc(1)
        self.move(self.one, "v0.3.0-rc1")

    def next(self):
        return self.flow(self.lib, "--next")

    def test_a_correction_typed_in_the_library_holds_the_release_as_it_always_did(self):
        self.flow(self.lib, "--notes", "0.3.0", "--fates", "entrou=1", "--kinds", "correção=1")
        self.assertNotIn("/release --close", self.next())  # as it always did: the correction holds
        self.notes(self.one)  # the prover says ok of the rc; the author's correction is still to build
        self.assertNotIn("/release --close", self.next())

    def test_a_correction_built_into_a_newer_rc_no_longer_holds_it(self):
        self.flow(self.lib, "--notes", "0.3.0", "--fates", "entrou=1", "--kinds", "correção=1")
        with mock.patch.dict(os.environ, {"GIT_COMMITTER_DATE": "2099-01-01T12:00:00+00:00"}):
            self.rc(2)  # the fix, cut as a new rc after those notes
        self.move(self.one, "v0.3.0-rc2")
        self.notes(self.one)
        self.assertIn("`v0.3.0-rc2` foi provada por one", self.next())

    def test_a_request_of_the_prover_holds_the_release_the_author_approved(self):
        self.flow(self.lib, "--notes", "0.3.0", "--fates", "aprovou=1")
        self.notes(self.one, "--asked", "R1")
        self.assertNotIn("/release --close", self.next())


if __name__ == "__main__":
    unittest.main()
