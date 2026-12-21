"""Found by the hostile review of F115 (collision): the dot that separates the parts of a version is also the full
stop. A mark that closes a sentence (`move to lib@v0.3.0-rc1.`) is no mark at all: the header never says the library
is ahead of that item, and two open items written so are no problem of the plan. F61 gave the same to a version named
"at the end of a sentence" (`plan.versions_in`)."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_rc import Arcade  # noqa: E402


class AMarkAtTheEndOfASentenceTest(Arcade):
    def items(self, *rows):
        road = self.one / "docs" / "ROADMAP.md"
        road.write_text(road.read_text().replace("| G1 | the first screen | |\n",
                                                 "| G1 | the first screen | |\n" + "".join(r + "\n" for r in rows)))

    def test_a_new_rc_is_said_on_an_item_whose_mark_ends_the_sentence(self):
        self.items("| G2 | move to lib@v0.3.0-rc1. The count past 99 is tested again | |")
        self.rc(1)
        self.rc(2)
        self.assertIn("- 📦 lib soltou `v0.3.0-rc2`: G2 ainda diz `v0.3.0-rc1`", self.flow(self.one))

    def test_a_final_is_said_on_an_item_whose_mark_ends_the_row(self):
        self.items("| G2 | the new count, with lib@v0.2.0. | |")
        self.rc(1)
        self.assertIn("- 📦 lib soltou `v0.3.0-rc1`: G2 ainda diz `v0.2.0`", self.flow(self.one))

    def test_two_open_items_whose_marks_end_the_sentence_are_a_problem_of_the_plan(self):
        self.items("| G2 | move to lib@v0.3.0-rc1. | |", "| G3 | move to lib@v0.3.0-rc2. | |")
        self.assertIn("🔴 G2 e G3 movem para `lib`", self.flow(self.one))


if __name__ == "__main__":
    unittest.main()
