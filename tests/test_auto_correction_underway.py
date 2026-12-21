"""In auto, a correction already `doing` is work to build: a new test is not asked over it."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_flow  # noqa: E402


class HostileTest(unittest.TestCase):
    setUp, tearDown = test_flow.FlowTest.setUp, test_flow.FlowTest.tearDown
    run_flow, set_states = test_flow.FlowTest.run_flow, test_flow.FlowTest.set_states
    auto, direct = test_flow.FlowTest.auto, test_flow.FlowTest.direct

    def test_auto_finishes_the_correction_underway_before_asking_a_new_test(self):
        self.direct()
        self.set_states(F2="dev", F3="dev", F4="dev", F5="todo")
        self.run_flow("--notes", "0.2.0", "--fates", "entrou=1", "--kinds", "correção=1")
        self.assertTrue(self.auto()["run"].startswith("/feature"), "the setup: the correction is to build")
        self.set_states(F2="dev", F3="dev", F4="dev", F5="doing")
        st = self.auto()
        self.assertTrue((st["run"] or "").startswith("/feature"), st)


if __name__ == "__main__":
    unittest.main()
