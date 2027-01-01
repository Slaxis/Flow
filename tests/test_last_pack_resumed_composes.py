"""The last pack left composes the release, also when a session that stopped midway left it underway."""
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_packs_of_the_release import TODO, Written  # noqa: E402

DEV, DOING = ("dev", ""), ("doing", "")


class HostileTest(unittest.TestCase):
    setUp, write, flow, set_state = Written.setUp, Written.write, Written.flow, Written.set_state

    def step(self):
        return json.loads(self.flow("--auto"))

    def test_the_last_pack_resumed_still_composes_the_release(self):
        packs = [("P1", "Casco", "F1", "Barco"), ("P2", "Vela", "F2, F3", "Barco")]
        self.write({"F1": DEV, "F2": TODO, "F3": TODO}, packs, [("Barco", "P1, P2")], "auto")
        self.assertIn("--release", self.step()["run"], "the setup: not started, the last pack composes")
        self.set_state("F2", "doing"), self.set_state("F3", "doing")
        step = self.step()
        self.assertEqual(step["ids"], ["F2", "F3"], "the setup: the same pack, underway")
        composed = "--release" in step["run"]
        self.set_state("F2", "dev"), self.set_state("F3", "dev")
        after = self.step()
        self.assertTrue(composed or "--release" in (after["run"] or ""), f"nothing composes the release: {step['run']}, then {after['why']}")

    def test_only_the_last_one_composes(self):
        todo, empty = ("P2", "Vela", "F2", "Barco"), ("P2", "Vela", "", "Barco")
        for name, features, packs in (("another pack to build", {"F1": DOING, "F2": TODO}, [("P1", "Casco", "F1", "Barco"), todo]),
                                      ("the rest of its own pack", {"F1": DOING, "F2": TODO}, [("P1", "Casco", "F1, F2", "Barco"), ("P2", "Vela", "F2", "Barco")]),
                                      ("a pack with no feature yet", {"F1": DOING}, [("P1", "Casco", "F1", "Barco"), empty])):
            with self.subTest(name):
                self.write(features, packs, [("Barco", "P1, P2")], "auto")
                self.assertEqual(self.step()["run"], "/feature [F1] --dont-ask")
        self.write({"F1": TODO}, [("P1", "Casco", "F1", "Barco"), empty], [("Barco", "P1, P2")], "auto")
        self.assertEqual(self.step()["run"], "/feature [F1] --dont-ask", "nor does the last one with features, while another waits for its own")


if __name__ == "__main__":
    unittest.main()
