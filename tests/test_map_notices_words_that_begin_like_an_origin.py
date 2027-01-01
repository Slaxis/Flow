"""Hostile review: what one will notice, when its first words are the ones that say where a release came from."""
import unittest

import test_map_of_the_releases as base


class OriginTest(base.Map):
    def test_the_words_of_the_author_are_not_taken_for_the_origin(self):
        for sees in ("harvested crops go to the barn · the barn has a door", "planned trips show on the map · they open offline"):
            with self.subTest(sees):
                self.write({"F1": base.TODO}, [("P1", "um", "F1", "Casa")], [("Casa", "P1")])
                self.road.write_text(self.road.read_text(encoding="utf-8").replace("| planned · x |", f"| planned · 2027-01-01 · {sees} |"), encoding="utf-8")
                self.assertIn(f"| {sees} |", self.flow("--map"))


if __name__ == "__main__":
    unittest.main()
