"""Hostile review: `--map --fix` with two open releases of one name, one of them numbered already."""
import unittest

import test_map_of_the_releases as base


class NamesakeTest(base.Map):
    def test_the_id_of_a_release_that_has_one_is_not_written_over_by_its_namesake(self):
        self.write({"F1": base.TODO, "F2": base.TODO}, [("P1", "um", "F1", "Casa"), ("P2", "dois", "F2", "Casa")], [("Casa", "P1")])
        self.flow("--map", "--fix")
        text = self.road.read_text(encoding="utf-8")
        row = "| Casa | P1 | planned · x | L1 |"
        self.assertIn(row, text, "the setup")
        self.road.write_text(text.replace(row, row + "\n| Casa | P2 | planned · y | |"), encoding="utf-8")
        self._fix()
        self.assertIn(row, self.road.read_text(encoding="utf-8"))

    def _fix(self):
        """Refused or done, both would do: what matters is the row that had its id."""
        try:
            self.flow("--map", "--fix")
        except AssertionError as e:
            self.assertIn("nada foi escrito", str(e))


if __name__ == "__main__":
    unittest.main()
