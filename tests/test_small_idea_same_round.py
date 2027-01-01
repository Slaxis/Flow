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

    def closing(self):
        return json.loads(self.flow("--auto"))["run"] == "/release --close" and "/release --close" in self.flow("--next")

    def test_any_line_before_or_after_the_approval_changes_nothing(self):
        """An approval typed twice, or after notes that neither approved nor asked for a correction."""
        for mode, case in self.each():
            for first in (("aprovou=1", ""), ("entrou=1", "expansão=1"), ("answered=1", "")):
                self.start(mode, case)
                self.built("F2", version="0.1.1")
                self.flow("--notes", "0.1.1", "--fates", first[0], "--kinds", first[1])
                self.approve("0.1.1")
                self.assertTrue(self.closing(), first)

    def test_let_go_is_let_go_when_the_version_moves(self):
        for mode, case in self.each():
            self.start(mode, case)
            self.built("F2", version="0.1.1")
            self.approve("0.1.1")
            self.version("0.1.2")
            self.assertEqual(json.loads(self.flow("--auto"))["kind"], "test", "the new version has its test, and F4 is not built for it")
            self.approve("0.1.2")
            self.assertTrue(self.closing())

    def test_an_idea_planned_in_the_next_release_is_work_of_it(self):
        for mode in MODES:
            for pointer in (None, ("F4", "F1, F2, F4, F3")):
                with self.subTest(mode=mode, pointer=pointer):
                    self.start(mode, "with no pointer")
                    self.built("F2", version="0.1.1")
                    self.approve("0.1.1")
                    kept = self.ledger.read_text(encoding="utf-8")
                    self.plan({"F1": ("done", ""), "F2": ("done", ""), "F3": TODO, "F4": TODO},
                              [("P1", "Casco", "F1, F2", "0.1.1 Barco"), ("P2", "Som", "F4", "Canoa")], mode, pointer,
                              [("Canoa", "P2"), ("0.1.1 Barco", "P1")])
                    self.version("0.1.1")
                    self.ledger.write_text(kept, encoding="utf-8")
                    self.assertFalse(self.closing(), "nothing of it is built")
                    self.assertRegex(self.flow("--pack", "Canoa"), r"próximo \| \*\*Som\*\* \(P2\) .*\| 0/1 \|")

    def test_the_newest_word_wins(self):
        """F4 was an idea, and the next test asks for it as a correction: it is promised, and an approval does not let go of it."""
        self.start("auto", "with no pointer")
        self.built("F2", version="0.1.1")
        self.notes(1, "F4", version="0.1.1")
        self.version("0.1.2")
        self.assertEqual(self.asked(), "F4")
        self.approve("0.1.2")
        self.assertFalse(self.closing())

    def test_an_item_is_asked_as_one_thing_only(self):
        self.start("auto", "with no pointer")
        before = self.ledger.read_text(encoding="utf-8")
        said = self.flow("--notes", "0.1.0", "--fates", "entrou=2", "--kinds", "correção=1,expansão=1", "--round", "F2,F4", "--ideas", "F4", ok=False)
        self.assertIn("F4: in --round and in --ideas", said)
        self.assertEqual(self.ledger.read_text(encoding="utf-8"), before)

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
        self.assertEqual((line["expand"], line["correct"], line["satisfaction"], line["round"], line["ideas"]), (1, 1, 0.5, ["F2"], {"F4": "Barco"}))


if __name__ == "__main__":
    unittest.main()
