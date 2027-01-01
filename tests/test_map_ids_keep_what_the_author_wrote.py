"""Hostile review: `--map --fix` with a cell of the column Id that is written, and that the plan does not read as an id."""
import unittest

import test_map_of_the_releases as base


class WrittenIdTest(base.Map):
    def test_a_cell_the_author_filled_is_not_taken_for_an_empty_one(self):
        for cell in ("PROJ-12", "L01"):
            with self.subTest(cell):
                self.write({"F1": base.TODO, "F2": base.TODO}, [("P1", "um", "F1", "Casa"), ("P2", "dois", "F2", "Barco")], [("Casa", "P1"), ("Barco", "P2")])
                text = self.road.read_text(encoding="utf-8")
                text = text.replace("| O que o autor vê |\n|---|---|---|", "| O que o autor vê | Id |\n|---|---|---|---|")
                text = text.replace("| Casa | P1 | planned · x |", f"| Casa | P1 | planned · x | {cell} |")
                self.road.write_text(text, encoding="utf-8")
                try:
                    self.flow("--map", "--fix")
                except AssertionError as e:  # a refusal would do too
                    self.assertNotIn("Traceback", str(e))
                row = next(line for line in self.road.read_text(encoding="utf-8").splitlines() if line.startswith("| Casa |"))
                self.assertIn(cell, row)


if __name__ == "__main__":
    unittest.main()
