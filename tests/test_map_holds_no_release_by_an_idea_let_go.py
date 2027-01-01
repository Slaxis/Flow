"""The map: a release the author approved waits for its close, also with a small idea of the notes still open."""
import unittest

import test_small_idea_same_round as idea


class LetGoTest(idea.asked.Asked):
    start, approve = idea.SmallIdeaTest.start, idea.SmallIdeaTest.approve

    def test_the_map_says_to_close_what_the_next_step_closes(self):
        self.start("manual", "with no pointer")
        self.built("F2", version="0.1.1")
        self.approve("0.1.1")
        text = self.flow("--map")
        self.assertIn("/release --close", text, "the setup: the line under the map says to close it")
        row = next(line for line in text.splitlines() if line.startswith("|") and "Barco" in line)
        self.assertIn("fechar", row)


if __name__ == "__main__":
    unittest.main()
