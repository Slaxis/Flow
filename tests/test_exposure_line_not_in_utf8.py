"""Found by the hostile review of T71 (promise): one line of the ledger holds a letter that is not UTF-8 (an accent
added by an editor or a shell in the encoding of Windows). That line cannot be read, and instead of being left out it
stops the command: the traffic typed is not written."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_exposure  # noqa: E402


class ALineNotInUtf8Test(unittest.TestCase):
    serve, setUp = test_exposure.ExposureTest.serve, test_exposure.ExposureTest.setUp
    run_it = test_exposure.ExposureTest.run_it

    def test_a_line_that_is_not_utf8_is_left_out_and_the_others_are_read(self):
        self.run_it("--cloners", "11")
        with self.ledger.open("ab") as f:
            f.write('{"kind": "batch", "note": "revisão"}\n'.encode("cp1252"))
        self.assertIn("\nlevel 2\n", self.run_it("--cloners", "0"))


if __name__ == "__main__":
    unittest.main()
