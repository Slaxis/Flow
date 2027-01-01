"""In semi a round of fixes waits for the yes, also when the correction entered a pack already built."""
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

    def test_a_correction_in_a_pack_already_built_stops_for_the_yes(self):
        built, features = ("P2", "Vela", "F2", "Barco"), {"F1": DEV, "F2": DEV, "F3": TODO}
        (self.dir / "VERSION").write_text("0.2.0\n", encoding="utf-8")
        self.write({"F1": DEV, "F2": DEV}, [("P1", "Casco", "F1", "Barco"), built], [("Barco", "P1, P2")], "semi")
        self.assertEqual(self.step()["kind"], "test", "the setup: the release was built, and waits for the hand test")
        self.write(features, [("P1", "Casco", "F1", "Barco"), built, ("P3", "Conserto", "F3", "Barco")], [("Barco", "P1, P2, P3")], "semi")
        self.flow("--notes", "0.2.0", "--fates", "entrou=1", "--kinds", "correção=1")
        self.assertEqual((self.step()["run"], self.step()["stop"]), (None, True), "the setup: in a pack of its own, it stops")
        self.write(features, [("P1", "Casco", "F1, F3", "Barco"), built], [("Barco", "P1, P2")], "semi")
        step = self.step()
        self.assertEqual((step["run"], step["stop"]), (None, True), step)

    def test_a_yes_already_given_is_not_asked_again(self):
        """The first correction of the round is built, which moves the version, and the session stops."""
        (self.dir / "VERSION").write_text("0.2.0\n", encoding="utf-8")
        packs = [("P1", "Casco", "F1, F2, F3", "Barco")]
        self.write({"F1": DEV, "F2": TODO, "F3": TODO}, packs, [("Barco", "P1")], "semi")
        self.flow("--notes", "0.2.0", "--fates", "entrou=2", "--kinds", "correção=2")
        self.assertEqual(self.step()["then"], "/feature [F2, F3] --dont-ask --release")
        self.set_state("F2", "doing")
        self.assertEqual((self.step()["run"], self.step()["stop"]), ("/feature [F2] --dont-ask", False), "underway")
        self.set_state("F2", "dev"), (self.dir / "VERSION").write_text("0.2.1\n", encoding="utf-8")
        self.assertEqual((self.step()["run"], self.step()["stop"]), ("/feature [F3] --dont-ask --release", False), "and so is what is left of it")

    def test_a_stretch_all_underway_had_its_yes(self):
        self.write({"F1": TODO, "F2": TODO}, mode="semi")
        self.road.write_text(self.road.read_text(encoding="utf-8") + "\n## Trilha\n\n| Ponteiro | Trilha |\n|---|---|\n| F1 | F1, F2 |\n", encoding="utf-8")
        self.assertEqual(self.step()["kind"], "plan")
        self.set_state("F1", "doing")
        self.assertEqual((self.step()["run"], self.step()["stop"]), ("/feature [F1] --dont-ask --release", False))


if __name__ == "__main__":
    unittest.main()
