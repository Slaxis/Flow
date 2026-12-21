"""A value Flow cannot read is red, also in a flow.json that names no preset."""
import json
import subprocess
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_flow as base  # noqa: E402


class NoPresetTest(unittest.TestCase):
    setUp, tearDown, run_flow = base.FlowTest.setUp, base.FlowTest.tearDown, base.FlowTest.run_flow
    set_states, set_cfg, direct, auto = (base.FlowTest.set_states, base.FlowTest.set_cfg, base.FlowTest.direct,
                                         base.FlowTest.auto)

    def test_a_wrong_mode_is_red_with_a_preset(self):
        self.set_cfg(preset="client", mode="automatic")
        self.assertIn("🔴 `mode: automatic` não é um valor do Flow", self.run_flow())

    def test_a_wrong_mode_is_red_without_a_preset(self):
        self.set_cfg(mode="automatic")
        self.assertIn("🔴 `mode: automatic` não é um valor do Flow", self.run_flow())


if __name__ == "__main__":
    unittest.main()
