"""Found by the hostile review of F115 (collision): one open item that names the library twice is one item, and the
version it moves to is the newest it names. `/roadmap` rewrites the row "the tag changed and the change dated": with
the tag of before kept in that dated note, the header says the item still names the old one, though it names the
version the library just cut; and the same mark written twice in a row is said twice."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_rc import Arcade  # noqa: E402


class OneItemThatNamesTheLibraryTwiceTest(Arcade):
    def items(self, *rows):
        road = self.one / "docs" / "ROADMAP.md"
        road.write_text(road.read_text().replace("| G1 | the first screen | |\n",
                                                 "| G1 | the first screen | |\n" + "".join(r + "\n" for r in rows)))

    def test_an_item_rewritten_to_the_new_rc_is_not_behind_for_the_old_one_in_its_note(self):
        self.items("| G2 | move to lib@v0.3.0-rc2 (2026-12-21: was lib@v0.3.0-rc1) | |")
        self.rc(1)
        self.rc(2)
        out = self.flow(self.one)
        self.assertNotIn("movem para", out)  # one item: no problem of the plan, and that part holds
        self.assertNotIn("📦 lib", out)  # the library is not ahead of the item: it names v0.3.0-rc2

    def test_the_same_mark_twice_in_a_row_is_said_once(self):
        self.items("| G2 | move to lib@v0.3.0-rc1: take lib@v0.3.0-rc1 into addons | |")
        self.rc(1)
        self.rc(2)
        out = self.flow(self.one)
        self.assertEqual(out.count("📦 lib soltou `v0.3.0-rc2`: G2 ainda diz `v0.3.0-rc1`"), 1, out)


if __name__ == "__main__":
    unittest.main()
