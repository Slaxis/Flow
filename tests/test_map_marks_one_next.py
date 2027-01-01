"""Hostile review: two open releases of one name, and the mark of the next one."""
import unittest

import test_map_of_the_releases as base


class OneNextTest(base.Map):
    def test_only_one_line_is_the_next(self):
        self.write({"F1": base.TODO, "F2": base.TODO}, [("P1", "um", "F1", "Casa"), ("P2", "dois", "F2", "Casa")], [("Casa", "P1"), ("Casa", "P2")])
        self.assertEqual(self.flow("--map").count("▶️ próximo"), 1)


if __name__ == "__main__":
    unittest.main()
