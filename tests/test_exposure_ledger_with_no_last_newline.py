"""Found by the hostile review of T71 (promise): the ledger was edited by hand and its last line has no line break. The
new line is glued to it, neither can be read any more, and the next run says level 1: a level went down by itself."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_exposure  # noqa: E402


class TheLastLineHasNoLineBreakTest(unittest.TestCase):
    serve, setUp = test_exposure.ExposureTest.serve, test_exposure.ExposureTest.setUp
    run_it = test_exposure.ExposureTest.run_it

    def test_the_level_stays_on_when_the_last_line_has_no_line_break(self):
        self.run_it("--cloners", "11")
        self.ledger.write_text(self.ledger.read_text(encoding="utf-8").rstrip("\n"), encoding="utf-8")
        self.assertIn("\nlevel 2\n", self.run_it("--cloners", "0"))
        self.assertIn("\nlevel 2\n", self.run_it("--cloners", "0"))


if __name__ == "__main__":
    unittest.main()
