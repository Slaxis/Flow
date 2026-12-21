"""Found by the hostile review of F115 (collision, accents): the mark finds the name of the library without regard to
case by the rules of `re` (where `İ` and `i` are one letter), and then looks its path up in `uses` by `str.lower()`
(where `İ` becomes `i` and a dot above, two characters). A library named `İskelet` and the mark `iskelet@v0.3.0-rc1`
meet in the first and not in the second: the header of `flow.py` ends in a traceback (`StopIteration`). Every other
name of a project is matched by `.lower()` on both sides (`Workspace.project`, `rc.users`)."""
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_rc import Arcade  # noqa: E402


class ALibraryNamedWithADottedCapitalITest(Arcade):
    def setUp(self):
        super().setUp()
        (self.dir / ".claude" / "flow-workspace.json").write_text(json.dumps(
            {"title": "Arcade", "home": "lib", "projects": {"İskelet": "lib", "one": "games/one", "two": "games/two"}}))
        cfg = self.one / ".claude" / "flow.json"
        cfg.write_text(json.dumps({**json.loads(cfg.read_text()), "uses": {"İskelet": "addons/lib"}}))
        road = self.one / "docs" / "ROADMAP.md"
        road.write_text(road.read_text().replace("| G1 | the first screen | |\n",
                                                 "| G1 | the first screen | |\n| G2 | move to iskelet@v0.3.0-rc1 | |\n"))

    def test_the_header_is_printed_with_the_name_typed_in_lower_case(self):
        self.rc(1)
        self.rc(2)
        out = self.flow(self.one)  # the header, never a traceback
        self.assertIn("soltou `v0.3.0-rc2`: G2 ainda diz `v0.3.0-rc1`", out)


if __name__ == "__main__":
    unittest.main()
