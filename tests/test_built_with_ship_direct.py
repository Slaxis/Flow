"""With ship direct, a feature `built` and not merged is unfinished work: the plan is not empty."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_flow  # noqa: E402


class HostileTest(unittest.TestCase):
    setUp, tearDown = test_flow.FlowTest.setUp, test_flow.FlowTest.tearDown
    run_flow, set_states = test_flow.FlowTest.run_flow, test_flow.FlowTest.set_states
    auto, direct = test_flow.FlowTest.auto, test_flow.FlowTest.direct

    def all_done_but_one_built(self):
        self.direct()
        self.set_states(F2="done", F3="done", F4="done", F5="built")

    def test_auto_does_not_call_the_plan_empty_with_a_feature_built(self):
        self.all_done_but_one_built()
        st = self.auto()
        self.assertNotEqual(st["kind"], "empty", st)

    def test_manual_does_not_call_the_plan_empty_with_a_feature_built(self):
        self.all_done_but_one_built()
        path = self.dir / ".claude" / "flow.json"
        path.write_text(path.read_text().replace('"mode": "auto"', '"mode": "manual"')
                        .replace('"built": 1', '"built": 5'))  # the default limit
        self.assertIn("| 1 |", self.run_flow(), "the setup: the header counts it as planned")
        self.assertNotIn("plano está vazio", self.run_flow("--next"))


if __name__ == "__main__":
    unittest.main()
