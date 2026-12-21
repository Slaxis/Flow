"""F70, found by its hostile review: with the pointer reached and the release composed, a pack with no feature yet
is what waits. The step is the unfold, never the same compose again."""
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_track  # noqa: E402


class PointerReachedTest(unittest.TestCase):
    setUp, config, plan, flow = (test_track.TrackTest.setUp, test_track.TrackTest.config, test_track.TrackTest.plan,
                                 test_track.TrackTest.flow)

    def composed(self, pointer, track, packs="P1, P2"):
        """Um is composed, everything it has is in dev, and its pack P2 has no feature yet."""
        self.plan(pointer, track, {"F1": "dev", "F2": "dev", "F3": "dev"}, n=3, releases=f"| Um | {packs} | o primeiro |\n")
        road = self.dir / "docs" / "ROADMAP.md"
        road.write_text(road.read_text(encoding="utf-8").replace("| P1 | One | F1, F2, F3 | |",
                                                                 "| P1 | One | F1, F2, F3 | Um |\n| P2 | Two | | Um |"),
                        encoding="utf-8")

    def auto(self):
        return json.loads(self.flow("--auto"))

    def test_with_no_pointer_the_pack_to_unfold_is_what_waits(self):  # the control: green, what F70 gave
        self.config("auto")
        self.composed("", None)
        st = self.auto()
        self.assertEqual((st["run"], st["stop"]), (None, True))
        self.assertIn("o pack P2 de Um ainda não tem features", st["why"])
        self.config("manual")
        self.assertIn("👉 `/roadmap unfold Um` · o pack P2 ainda não tem features", self.flow("--next"))

    def test_with_the_pointer_reached_and_every_pack_built_the_hand_test_comes(self):  # the control: green
        self.config("auto")
        self.composed("F3", "F1, F2, F3", packs="P1")
        st = self.auto()
        self.assertEqual((st["run"], st["stop"], st["kind"]), (None, True, "test"))

    def test_auto_with_the_pointer_reached_does_not_compose_again_the_release_that_waits_for_its_pack(self):
        self.config("auto")
        self.composed("F3", "F1, F2, F3")
        st = self.auto()
        self.assertNotEqual(st["run"], "/feature --release --dont-ask", "nothing changes: the loop gets this step again")
        self.assertIn("o pack P2 de Um ainda não tem features", st["why"])

    def test_manual_with_the_pointer_reached_says_the_pack_that_waits(self):
        self.composed("F3", "F1, F2, F3")
        self.assertIn("👉 `/roadmap unfold Um` · o pack P2 ainda não tem features", self.flow("--next"))


if __name__ == "__main__":
    unittest.main()
