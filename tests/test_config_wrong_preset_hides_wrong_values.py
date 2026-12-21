"""A value Flow cannot read is red, also in a flow.json whose preset has a name Flow does not know."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_flow as base  # noqa: E402


class WrongPresetTest(unittest.TestCase):
    setUp, tearDown, run_flow = base.FlowTest.setUp, base.FlowTest.tearDown, base.FlowTest.run_flow
    set_cfg = base.FlowTest.set_cfg

    def test_a_wrong_mode_is_red_with_a_preset(self):  # the control: green
        self.set_cfg(preset="indie", mode="Auto")
        self.assertIn("🔴 `mode: Auto` não é um valor do Flow", self.run_flow())

    def test_a_wrong_mode_is_red_with_a_preset_typed_in_another_case(self):
        self.set_cfg(preset="Indie", mode="Auto")
        out = self.run_flow()
        self.assertIn("🔴 preset `Indie` não existe", out, "the setup: the name is refused")
        self.assertIn("🔴 `mode: Auto` não é um valor do Flow", out)

    def test_a_wrong_review_is_red_with_a_preset_that_does_not_exist(self):
        self.set_cfg(preset="solo", review=True)
        self.assertIn("🔴 `review: True` deveria ser um número de aprovações", self.run_flow())


if __name__ == "__main__":
    unittest.main()
