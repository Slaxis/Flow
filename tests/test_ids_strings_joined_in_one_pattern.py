"""Found by the hostile review of F196 (collision, a format built by joining): `without_comments` joins the patterns of
`strings` in one regex. Each one is a regex of its own (`strip_code` runs them one by one), and joined their groups are
numbered together: the `\\1` of the second means the group of the first, the string is not seen, and the comment
character inside it opens a comment that takes the id away."""
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_canon  # noqa: E402


class TwoPatternsOfStringsTest(unittest.TestCase):
    setUp, tearDown = test_canon.CanonTest.setUp, test_canon.CanonTest.tearDown
    write, deps = test_canon.CanonTest.write, test_canon.CanonTest.deps

    def linked(self, strings):
        self.write({test_canon.CanonTest.OWN: json.dumps(
            {"name": "gdscript", "ids": test_canon.CanonTest.IDS, "strings": strings})})
        return self.deps({"state/hanging.gd": "extends Node\n",
                          "body.gd": 'paint("#ff0000", "State.hanging")\n'}).get("body.gd")

    def test_a_string_pattern_with_a_group_of_its_own_still_hides_the_comment_character(self):
        triple, single = r"('''|\"\"\")[\s\S]*?\1", r"([\"'])(?:[^\\\n]|\\.)*?\1"
        self.assertEqual(self.linked([single]), {"state/hanging.gd"}, "alone, the pattern works")
        self.assertEqual(self.linked([triple, single]), {"state/hanging.gd"}, "beside another, the same pattern")

    def test_a_string_pattern_with_a_flag_of_its_own_stops_nothing(self):
        single = r'"(?:[^"\\\n]|\\.)*"'
        self.assertEqual(self.linked([r'(?s)""".*?"""', single]), {"state/hanging.gd"})


if __name__ == "__main__":
    unittest.main()
