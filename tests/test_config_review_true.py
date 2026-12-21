"""`review: true` is not the number 1."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_flow  # noqa: E402


class ReviewTrueTest(test_flow.FlowTest):
    def test_hostile_a_review_that_is_not_a_number_is_wrong(self):
        team = dict(preset="team", ship="pr", provider="none", tracker="none", origin="harvested")
        self.set_cfg(**team, review="1")
        self.assertIn("🔴 `review: 1` deveria ser um número", self.run_flow(), "the text is refused")
        self.set_cfg(**team, review=True)
        self.assertIn("🔴 `review: True` deveria ser um número", self.run_flow())


def load_tests(loader, tests, pattern):
    return unittest.TestSuite([ReviewTrueTest("test_hostile_a_review_that_is_not_a_number_is_wrong")])
