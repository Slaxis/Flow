"""F134: `/roadmap` is the first command of Flow after an update. It runs `flow.py --save` first, for the numbers
before, and `flow.py --since` last, for the reply: "the reply opens with what the second call prints". What changed
is in the call the reply is made of, not spent by the one that only keeps the numbers."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_flow as base  # noqa: E402


class WhatChangedSpentBySaveTest(unittest.TestCase):
    setUp, tearDown, run_flow, with_an_update = (base.FlowTest.setUp, base.FlowTest.tearDown, base.FlowTest.run_flow,
                                                 base.FlowTest.with_an_update)

    def test_the_header_of_the_reply_opens_with_what_changed_when_the_numbers_were_saved_first(self):
        run, _, installed = self.with_an_update("0.15.0")
        saved = self.dir / "scratch" / "flow.json"
        run("--save", str(saved))  # first
        reply = run("--since", str(saved))  # last, for the reply
        self.assertEqual(reply.splitlines()[0], f"🆕 **O Flow se atualizou: 0.15.0 → {installed}** · o que mudou",
                         "the call that keeps the numbers spent what changed, and the reply opens without it")


if __name__ == "__main__":
    unittest.main()
