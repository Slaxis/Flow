"""/release ids writes the id and nothing else: a bar typed in the words of a release does not cost the words after it."""
import unittest

import test_packs_of_the_release as base
from project.plan import Plan
from project.project import Project
from release.map import number


class WordsKeptTest(base.Written):
    def test_what_follows_a_bar_in_the_words_stays_in_the_roadmap(self):
        self.write({"F1": base.TODO}, [("P1", "um", "F1", "Casa")], [("Casa", "P1")])
        text = self.road.read_text(encoding="utf-8")
        self.road.write_text(text.replace("| Casa | P1 | planned · x |", "| Casa | P1 | planned · ligar | desligar a luz |"), encoding="utf-8")
        self.assertIn("desligar a luz", self.road.read_text(encoding="utf-8"), "the setup")
        self.assertIn("sem id", self.flow("--map"), "the setup: the release is read, and has no id")
        p = Project(self.dir, self.dir / ".claude/flow.json")
        try:  # written or refused, the words stay
            number(p, Plan.load(p))
        except ValueError:
            pass
        self.assertIn("desligar a luz", self.road.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
