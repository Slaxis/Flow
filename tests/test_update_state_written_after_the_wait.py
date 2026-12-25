"""F134, from its hostile review (both agents): the check reads the state, waits for the remote, and writes the state
back. A header of another session that showed what changed in those seconds cleared it: the write after the wait
must not bring it back, or it is said a second time."""
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills" / "flow" / "scripts"))
import update  # noqa: E402


class StateWrittenAfterTheWaitTest(unittest.TestCase):
    def test_what_a_header_cleared_during_the_wait_is_not_written_back(self):
        with tempfile.TemporaryDirectory() as tmp:
            state = Path(tmp) / "flow-update.json"
            state.write_text(json.dumps({"seen": "1.0.0", "changed": {"from": "0.9.0", "to": "1.0.0"}}), encoding="utf-8")

            def a_header_shows_it_meanwhile(have):
                update.shown()
                return "v99.0.0"

            with mock.patch.object(update, "STATE", state), \
                    mock.patch.object(update, "newest_release", a_header_shows_it_meanwhile), \
                    mock.patch.object(update, "why_not", lambda tag: "it is not on `main`"):
                said = update.follow(update.read_state(), "1.0.0")
            kept = json.loads(state.read_text(encoding="utf-8"))
        self.assertIn("99.0.0 is out", said["systemMessage"])
        self.assertEqual(kept.get("told"), "v99.0.0")
        self.assertNotIn("changed", kept, "the header had shown it: it came back with the write after the wait")


if __name__ == "__main__":
    unittest.main()
