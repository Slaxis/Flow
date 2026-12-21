"""Found by the hostile review of F115 (collision): the mark of moving is read without regard to case, the name of the
library and the tag alike (`re.I` over the whole mark), and the tag it took is then ranked by the patterns of a tag,
which know lower case only. `lib@v0.3.0-RC1` in the row of an open item is taken as the mark and, once the library has
any version cut, the header of `flow.py` ends in a traceback instead of saying whether the library is ahead."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_rc import Arcade  # noqa: E402


class AMarkWrittenInUpperCaseTest(Arcade):
    def items(self, *rows):
        road = self.one / "docs" / "ROADMAP.md"
        road.write_text(road.read_text().replace("| G1 | the first screen | |\n",
                                                 "| G1 | the first screen | |\n" + "".join(r + "\n" for r in rows)))

    def test_the_header_is_printed_with_an_rc_written_in_upper_case(self):
        self.items("| G2 | move to lib@v0.3.0-RC1 | |")  # the author writes RC1; the tag is v0.3.0-rc1
        self.rc(1)
        self.rc(2)
        out = self.flow(self.one)  # the header, never a traceback
        self.assertIn("### One", out)

    def test_the_header_is_printed_with_a_final_written_in_upper_case(self):
        self.items("| G2 | MOVE TO LIB@V0.2.0 | |")
        self.rc(1)
        out = self.flow(self.one)
        self.assertIn("### One", out)


if __name__ == "__main__":
    unittest.main()
