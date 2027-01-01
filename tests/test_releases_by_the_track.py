"""F271: the open releases stand in the order they will be built, the one of the track, on every screen."""
import json
import unittest

import test_packs_of_the_release as base
from project.plan import Plan
from project.project import Project

TODO, DEV = base.TODO, ("dev", "")


class ByTheTrackTest(base.Written):
    def plan(self, track=None, states=None, **cfg):
        """Three releases, written A, B, C in the roadmap."""
        self.write({"F1": TODO, "F2": TODO, "F3": TODO, "F4": TODO, **(states or {})},
                   [("P1", "um", "F1", "Casa"), ("P2", "dois", "F2, F4", "Barco"), ("P3", "três", "F3", "Ponte")],
                   [("Casa", "P1"), ("Barco", "P2"), ("Ponte", "P3")], **cfg)
        if track:
            self.road.write_text(self.road.read_text(encoding="utf-8") + f"\n## Trilha\n\n| Ponteiro | Trilha |\n|---|---|\n| — | {track} |\n", encoding="utf-8")

    def order(self):
        now = Plan.load(Project(self.dir, self.dir / ".claude/flow.json"))
        names = [r["name"] for r in now["releases"]]
        self.assertEqual([r["name"] for r in now.rows], names, "the rows and the list tell one order")
        return names

    def test_the_first_feature_left_on_the_track_says_the_place(self):
        self.plan("F4, F3, F1, F2")
        self.assertEqual(self.order(), ["Barco", "Ponte", "Casa"])
        self.assertIn("### 📋 Barco", self.flow("--pack"))

    def test_what_is_built_no_longer_holds_the_place(self):
        self.plan("F4, F3, F1, F2", {"F4": DEV})
        self.assertEqual(self.order(), ["Ponte", "Casa", "Barco"])

    def test_with_no_track_the_order_is_the_roadmaps(self):
        self.plan()
        self.assertEqual(self.order(), ["Casa", "Barco", "Ponte"])

    def test_a_release_off_the_track_comes_after_in_the_order_of_the_roadmap(self):
        self.plan("F3")
        self.assertEqual(self.order(), ["Ponte", "Casa", "Barco"])

    def test_what_only_the_author_can_do_holds_no_place(self):
        self.plan("F2, F3, F1", {"F2": ("todo", "✋ abrir a conta"), "F4": DEV})
        self.assertEqual(self.order(), ["Ponte", "Casa", "Barco"])

    def test_the_automatic_flow_builds_the_release_the_table_shows(self):
        self.plan("F3, F1, F2, F4", mode="auto")
        self.assertEqual(json.loads(self.flow("--auto", "--go"))["release"], "Ponte")


if __name__ == "__main__":
    unittest.main()
