"""--sync --fix writes the state and keeps the rest of a row with no closing pipe."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_flow  # noqa: E402


class HostileTest(unittest.TestCase):
    setUp, tearDown = test_flow.FlowTest.setUp, test_flow.FlowTest.tearDown
    run_flow, set_states = test_flow.FlowTest.run_flow, test_flow.FlowTest.set_states
    auto, direct = test_flow.FlowTest.auto, test_flow.FlowTest.direct

    def test_fix_keeps_the_proof_of_a_row_with_no_closing_pipe(self):
        path = self.dir / "docs" / "CHECKLIST.md"
        path.write_text("# Checklist\n\n| Id | Feature | Depende de | Estado | Prova |\n|---|---|---|---|---|\n"
                        "| F3 | the third | F2 | todo | the author's proof\n")
        test_flow.sh(self.dir, "git", "branch", "feature/F3-x")
        self.assertIn("F3: todo -> doing", self.run_flow("--sync", "--fix"))
        text = path.read_text()
        self.assertIn("| doing |", text, "the setup: the state was written")
        self.assertIn("the author's proof", text)


if __name__ == "__main__":
    unittest.main()
