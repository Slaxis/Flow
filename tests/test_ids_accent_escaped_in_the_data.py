"""Found by the hostile review of F196 (collision, accents): the files the data names are looked for in the raw text of the
JSON, and there an accented letter may be written `\\u00e1`, as `json.dumps` writes it by default: the same id, another
text. The file it names is said to be dead code."""
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_canon  # noqa: E402


class AnAccentEscapedInTheDataTest(unittest.TestCase):
    setUp, tearDown = test_canon.CanonTest.setUp, test_canon.CanonTest.tearDown
    write, run_canon = test_canon.CanonTest.write, test_canon.CanonTest.run_canon

    def dead(self, ascii_only):
        ids = test_canon.CanonTest.IDS
        self.write({
            test_canon.CanonTest.OWN: json.dumps({"name": "gdscript", "ids": ids}),
            "things/scenery/árvore.gd": "extends Node\n", "things/scenery/orphan.gd": "extends Node\n",
            "things/backdrops.json": json.dumps([{"id": "Thing.backdrop.park", "layers": ["Thing.scenery.árvore"]}],
                                                ensure_ascii=ascii_only)})
        return {d["file"] for d in self.run_canon()["dead_code_candidates"]}

    def test_the_same_json_with_the_accent_escaped_names_the_same_file(self):
        self.assertEqual(self.dead(False), {"things/scenery/orphan.gd"}, "the accent written as it is")
        self.assertEqual(self.dead(True), {"things/scenery/orphan.gd"}, "the accent escaped, the same JSON")


if __name__ == "__main__":
    unittest.main()
