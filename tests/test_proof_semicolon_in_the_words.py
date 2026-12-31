"""Collision: the `;` that separates two entries of the proof and a `;` inside the author's words. The rest of the
entry, after it, is read as a new entry that starts with the words: a version they mention counts as tested."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_flow  # noqa: E402

sys.path.insert(0, str(test_flow.SCRIPT.parent))
from project.version import versions_proved  # noqa: E402

HEAD = "# Checklist\n\n| Id | Feature | Depende de | Estado | Prova |\n|---|---|---|---|---|\n"
DEV = "| F2 | x | | dev | |\n| F3 | x | | dev | |\n| F4 | x | | dev | |\n"
ENTRY = '2026-12-01 · 0.1.9 · the build of dev · "tudo ok{} a 0.2.0 eu ainda não abri" · aprovou'


class HostileTest(unittest.TestCase):
    setUp, tearDown = test_flow.FlowTest.setUp, test_flow.FlowTest.tearDown
    run_flow, auto, direct = test_flow.FlowTest.run_flow, test_flow.FlowTest.auto, test_flow.FlowTest.direct

    def release_ready(self, proof: str):
        """The release Second all in dev at 0.2.0, and one entry in the row of the hand test: a test of 0.1.9."""
        self.direct()
        (self.dir / "docs" / "CHECKLIST.md").write_text(HEAD + f"| T1 | the hand test | | todo | {proof} |\n" + DEV,
                                                        encoding="utf-8")

    def test_a_version_the_words_mention_is_not_tested(self):  # the control: green
        self.assertEqual(versions_proved(ENTRY.format(",")), {(0, 1, 9)})
        self.release_ready(ENTRY.format(","))
        self.assertEqual(self.auto()["kind"], "test")

    def test_the_entry_still_proves_only_the_version_it_starts_with(self):
        self.assertEqual(versions_proved(ENTRY.format(";")), {(0, 1, 9)})

    def test_a_semicolon_in_the_words_does_not_close_a_release_nobody_tried(self):
        self.release_ready(ENTRY.format(";"))
        st = self.auto()
        self.assertNotEqual(st["run"], "/release --close", st)


if __name__ == "__main__":
    unittest.main()
