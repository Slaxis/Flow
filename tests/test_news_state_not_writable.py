"""F134, found by its hostile review (promise): the header shows what changed only when it can clear the record first.
Where the command reads the home folder and cannot write it (the Bash of Claude Code in a sandbox writes only under
the project; a home mounted read-only in a container), `update.shown()` raises, `news` answers nothing, and the two
versions wait forever: no command of Flow ever opens with what changed, though the update kept them for it."""
import json
import os
import stat
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_flow  # noqa: E402


class NewsWithAStateThatCannotBeWrittenTest(test_flow.FlowTest):
    @unittest.skipIf(hasattr(os, "geteuid") and os.geteuid() == 0, "root writes anywhere")
    def test_hostile_the_first_header_opens_with_what_changed_where_the_state_cannot_be_written(self):
        run, state, installed = self.with_an_update("0.15.0")
        # Read, and not written: on Windows the file refuses to be replaced, elsewhere the folder takes nothing new.
        locked, mode = (state, stat.S_IREAD) if sys.platform == "win32" else (state.parent, 0o555)
        before = locked.stat().st_mode
        os.chmod(locked, mode)
        try:
            first = run()
            kept = json.loads(state.read_text(encoding="utf-8"))
        finally:
            os.chmod(locked, before)
            for left in state.parent.glob("*.flow-new"):  # what the refused write leaves behind
                os.chmod(left, stat.S_IWRITE | stat.S_IREAD)
        self.assertIn("changed", kept, "the setup: the two versions still wait to be shown")
        self.assertEqual(first.splitlines()[0], f"🆕 **O Flow se atualizou: 0.15.0 → {installed}** · o que mudou",
                         "an update waits to be told, and the first header says nothing of it")


def load_tests(loader, tests, pattern):
    return unittest.TestSuite([NewsWithAStateThatCannotBeWrittenTest(
        "test_hostile_the_first_header_opens_with_what_changed_where_the_state_cannot_be_written")])
