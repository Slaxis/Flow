"""Found by the hostile review of F196 (collision, the separator that is not there): with `parts` 1 an id is the name of
its file ("river"). The code and the raw data are read by the pattern of the project, but what a declaration cites passes
first by `"." in s`: an id with no dot is dropped there, and the link through the data is lost."""
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_canon  # noqa: E402


class AnIdOfOnePartTest(unittest.TestCase):
    setUp, tearDown = test_canon.CanonTest.setUp, test_canon.CanonTest.tearDown
    write, deps = test_canon.CanonTest.write, test_canon.CanonTest.deps

    def test_what_the_data_declares_under_an_id_with_no_dot_is_followed(self):
        ids = {"pattern": r"[\"']([a-z_]\w*)[\"']", "parts": 1, "data": [".json"], "declared_by": "id"}
        self.write({test_canon.CanonTest.OWN: json.dumps({"name": "gdscript", "ids": ids})})
        d = self.deps({
            "scenery/river.gd": "extends Node\n", "state/hanging.gd": "extends Node\n",
            "body.gd": 'var s = "hanging"\nvar b = "sewer"\n',
            "backdrops.json": json.dumps([{"id": "sewer", "layers": ["river"]}])})
        self.assertIn("state/hanging.gd", d["body.gd"], "cited in the code, the id of one part is followed")
        self.assertIn("scenery/river.gd", d["body.gd"], "and so is what the data declares under it")


if __name__ == "__main__":
    unittest.main()
