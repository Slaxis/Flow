"""Collision: a pack with no feature yet (an unfold in progress) counts as a pack all in dev."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_flow  # noqa: E402


class EmptyPackTest(unittest.TestCase):
    setUp, tearDown = test_flow.FlowTest.setUp, test_flow.FlowTest.tearDown
    run_flow, data, auto = test_flow.FlowTest.run_flow, test_flow.FlowTest.data, test_flow.FlowTest.auto
    direct, set_states = test_flow.FlowTest.direct, test_flow.FlowTest.set_states

    def plan(self, p3):
        self.direct()
        road = self.dir / "docs" / "ROADMAP.md"
        text = road.read_text().replace("| Second | P2 | open |", "| Second | P2, P3 | open |")
        road.write_text(text.replace("| P2 | More | F2, F3, F4 | Second |",
                                     f"| P2 | More | F2, F3, F4 | Second |\n| P3 | Export | {p3} | Second |"))
        self.set_states(F2="dev", F3="dev", F4="dev", F5="todo")

    def test_a_pack_with_a_feature_to_build_holds_the_release(self):  # the control: green
        self.plan("F5")
        self.assertEqual(self.auto()["run"], "/feature [F5] --dont-ask --release")

    def test_a_release_with_a_pack_still_to_unfold_is_not_ready_for_its_hand_test(self):
        self.plan("")
        self.assertIn("P3", self.data()["packs"], "the plan itself says P3 is open")
        self.run_flow("--notes", "0.2.0", "--fates", "aprovou=1")
        self.assertNotEqual(self.auto()["run"], "/release --close", "P3 of the release was never built")

    def test_what_waits_is_said_in_the_three_modes(self):
        self.plan("")
        self.set_states(F2="dev", F3="dev", F4="dev", F5="done")
        self.assertIn("o pack P3 de Second ainda não tem features", self.auto()["why"])
        path = self.dir / ".claude" / "flow.json"
        path.write_text(path.read_text().replace('"mode": "auto"', '"mode": "manual"'))
        self.assertIn("👉 `/roadmap unfold Second` · o pack P3 ainda não tem features", self.run_flow("--next"))


if __name__ == "__main__":
    unittest.main()
