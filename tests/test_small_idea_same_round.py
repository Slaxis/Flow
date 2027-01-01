"""F258: the small idea of a test enters the round of the corrections of the same notes, and never holds a release."""
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_what_was_asked_comes_first as asked  # noqa: E402

TODO, DOING, DEV, MODES = asked.TODO, asked.DOING, asked.DEV, asked.MODES
CASES = {"with no pointer": ([("P1", "Casco", "F1, F2, F4", "Barco"), ("P2", "Vela", "F3", "")], None, [("Barco", "P1")]),
         "at the pointer": ([("P1", "Casco", "F1, F2, F4", "Barco"), ("P2", "Vela", "F3", "")], ("F1", "F2, F4, F1, F3"), [("Barco", "P1")])}


class SmallIdeaTest(asked.Asked):
    """F1 was tested; F2 is the correction of its notes, F4 the small idea, F3 what comes in the next release."""
    def start(self, mode, case, **state):
        packs, pointer, releases = CASES[case]
        self.plan({"F1": DEV, "F2": TODO, "F3": TODO, "F4": TODO, **state}, packs, mode, pointer, releases)
        self.flow("--notes", "0.1.0", "--fates", "entrou=2", "--kinds", "correção=1,expansão=1", "--round", "F2", "--ideas", "F4")

    def approve(self, version):
        self.flow("--notes", version, "--fates", "aprovou=1")

    def each(self):
        for mode in MODES:
            for case in CASES:
                with self.subTest(mode=mode, case=case):
                    yield mode, case

    def test_the_round_has_both_before_the_remedy(self):
        for mode, case in self.each():
            self.start(mode, case)
            first = self.asked()
            self.assertEqual(first, "F2" if mode == "manual" and case == "at the pointer" else "F2, F4")

    def test_the_retest_waits_for_the_idea(self):
        for mode, case in self.each():
            self.start(mode, case)
            self.built("F2", version="0.1.1")
            self.assertEqual(self.asked(), "F4", "one test for the whole round")
            self.built("F4", version="0.1.2")
            self.assertEqual(json.loads(self.flow("--auto"))["kind"], "test")

    def test_an_approval_closes_with_the_idea_still_open(self):
        for mode, case in self.each():
            for state in (TODO, DOING):
                self.start(mode, case, F4=state)
                self.built("F2", version="0.1.1")
                self.approve("0.1.1")
                step = json.loads(self.flow("--auto"))
                self.assertEqual((step["run"], step["stop"]), ("/release --close", True), step)
                self.assertIn("F4", step["why"])
                line = self.flow("--next")
                self.assertIn("/release --close", line)
                self.assertIn("F4", line)
                self.assertNotIn("👉 `/pack", self.flow("--pack", "Barco"), "the table asks for nothing either")
                self.assertRegex(self.flow("--pack", "Barco"), r"\(P1\) .*\| 2/3 \|", "and counts only what is built")

    def test_a_correction_still_open_holds_it(self):
        for mode, case in self.each():
            self.start(mode, case)
            self.built("F4", version="0.1.1")
            self.approve("0.1.1")
            self.assertNotIn("/release --close", self.flow("--next") + self.flow("--auto"), "F2 was promised to this release, and is no idea")

    def test_an_idea_planned_in_the_next_release_is_work_of_it(self):
        """The ideas of a round that ended leave with it: a later approval lets go of its own only."""
        self.start("auto", "with no pointer")
        self.built("F2", version="0.1.1")
        self.approve("0.1.1")
        self.built("F3", version="0.2.0")
        self.approve("0.2.0")
        self.assertNotIn("/release --close", self.flow("--next"))

    def test_with_no_correction_there_is_no_round(self):
        self.plan({"F1": DEV, "F4": TODO}, [("P1", "Casco", "F1", "Barco"), ("P2", "Som", "F4", "")], "auto", releases=[("Barco", "P1")])
        before = self.ledger.read_text(encoding="utf-8")
        args = ("--notes", "0.1.0", "--fates", "aprovou=1,entrou=1", "--kinds", "expansão=1")
        self.assertIn("no round", self.flow(*args, "--ideas", "F4", ok=False))
        self.assertEqual(self.ledger.read_text(encoding="utf-8"), before)
        self.flow(*args)
        self.assertIn("/release --close", self.flow("--next"))

    def test_the_kind_and_the_satisfaction_stay(self):
        self.start("auto", "with no pointer")
        line = json.loads(self.ledger.read_text(encoding="utf-8").splitlines()[-1])
        self.assertEqual((line["expand"], line["correct"], line["satisfaction"], line["round"], line["ideas"]), (1, 1, 0.5, ["F2"], ["F4"]))


if __name__ == "__main__":
    unittest.main()
