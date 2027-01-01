"""F241: a project with no integration branch meets the hand test like any other. What is built there is `done`, never in `dev`, until the release takes
a version: with the pointer and without it the test is asked for, and whoever sent the notes of this version is not asked for the same test."""
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_track  # noqa: E402

ONE = "| Um | P1 | o primeiro |\n"
NO_DEV = {"stable": "main"}


class NoDevTest(unittest.TestCase):
    setUp, config, plan, flow = (test_track.TrackTest.setUp, test_track.TrackTest.config, test_track.TrackTest.plan,
                                 test_track.TrackTest.flow)

    def built(self, pointer=True, state="done", releases=ONE, closed=False):
        """One release, composed, everything in it built, no version taken yet."""
        self.plan("F3" if pointer else "", "F1, F2, F3" if pointer else None, {}, n=3, releases=releases)
        path = self.dir / "docs" / "CHECKLIST.md"
        text = path.read_text(encoding="utf-8")
        for i in ("F1", "F2", "F3"):
            text = text.replace(f"| {i} | item {i} |  | todo |", f"| {i} | item {i} |  | {state} |")
        path.write_text(text, encoding="utf-8")
        if closed:
            road = self.dir / "docs" / "ROADMAP.md"
            road.write_text("".join(f"{line[:-3]} 0.0.9 |\n" if line.startswith("| F") else line for line in
                                    road.read_text(encoding="utf-8").splitlines(keepends=True)), encoding="utf-8")

    def step(self):
        return json.loads(self.flow("--auto"))

    def notes(self, kind):
        fates = {"approval": ["aprovou=1"], "expansion": ["entrou=1", "--kinds", "expansion=1"], "correction": ["entrou=1", "--kinds", "correção=1"]}
        self.flow("--notes", "0.1.0", "--fates", *fates[kind])

    def test_the_last_pack_composes_the_release(self):  # the control
        self.config("auto", branches=NO_DEV)
        self.built(pointer=False, state="todo")
        self.assertIn("--release", self.step()["run"])

    def test_the_release_composed_waits_for_the_hand_test_with_the_pointer_and_without_it(self):
        for pointer in (True, False):
            with self.subTest(pointer=pointer):
                self.config("auto", branches=NO_DEV)
                self.built(pointer)
                st = self.step()
                self.assertEqual((st["run"], st["stop"], st["kind"]), (None, True, "test"), st["why"])
                self.assertIn("`v0.1.0`", st["why"], "the version, in a project with no dev to name")
                self.config(branches=NO_DEV)
                self.assertIn("👉 teste a build de `v0.1.0`", self.flow("--next"))

    def test_what_the_test_said_is_followed_as_in_any_project(self):
        for pointer in (True, False):
            for branches in (NO_DEV, {**NO_DEV, "integration": "dev"}):
                with self.subTest(pointer=pointer, branches=branches):
                    (self.dir / ".claude" / "flow-ledger.jsonl").unlink(missing_ok=True)
                    self.config("auto", branches=branches)
                    self.built(pointer, "dev" if "integration" in branches else "done")
                    self.notes("expansion")
                    self.assertIn("não trouxe correção", self.step()["why"], "tested, and not asked again")
                    self.notes("correction")
                    self.assertEqual(self.step()["kind"], "retest")
                    self.notes("approval")
                    self.assertEqual(self.step()["run"], "/release --close")
                    self.config(branches=branches)
                    self.assertIn("👉 `/release --close`", self.flow("--next"))

    def test_what_a_version_already_closed_asks_for_no_test(self):
        self.config("auto", branches=NO_DEV)
        self.built(pointer=False, closed=True)
        self.assertEqual(self.step()["kind"], "empty")

    def test_a_pack_to_detail_is_said_before_the_test(self):
        self.config("auto", branches=NO_DEV)
        self.built(pointer=False, releases="| Um | P1, P2 | o primeiro |\n")
        road = self.dir / "docs" / "ROADMAP.md"
        road.write_text(road.read_text(encoding="utf-8").replace("| P1 | One | F1, F2, F3 | |", "| P1 | One | F1, F2, F3 | |\n| P2 | Two | | |"), encoding="utf-8")
        self.assertIn("o pack P2 de Um ainda não tem features", self.step()["why"])


if __name__ == "__main__":
    unittest.main()
