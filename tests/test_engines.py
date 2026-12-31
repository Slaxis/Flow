"""F206: the blueprint (five stations) and the three engines (low, medium, high) are data; `--high <station>` raises one."""
import json
import subprocess
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_flow  # noqa: E402

FLOW = test_flow.SCRIPT.parents[1]
sys.path.insert(0, str(test_flow.SCRIPT.parent))
from step import engines  # noqa: E402
from sources import lang  # noqa: E402

LEVELS = ("low", "medium", "high")
OFF_ON = lambda hostile, verify, subagents: {"hostile": hostile, "verify": verify, "subagents": subagents}


class BlueprintTest(unittest.TestCase):
    data = json.loads((FLOW / "engines.json").read_text(encoding="utf-8"))

    def test_the_file_has_the_five_stations_with_their_four_settings_at_each_effort(self):
        self.assertEqual(list(self.data["stations"]), ["plan", "tests", "code", "attack", "check"])
        self.assertEqual(tuple(self.data["efforts"]), LEVELS)
        for name, station in self.data["stations"].items():
            for level in LEVELS:
                with self.subTest(f"{name} {level}"):
                    self.assertLessEqual({"many", "context", "angle", "join"}, set(station[level]))
        table = {n: [s[level]["many"] for level in LEVELS] for n, s in self.data["stations"].items()}  # decision 0029
        self.assertEqual(table, {"plan": [1, 1, 3], "tests": [1, 1, 3], "code": [1, 1, 1], "attack": [0, 1, 2], "check": [0, 0, 1]})

    def test_every_effort_turns_on_what_it_did_before_the_file(self):
        self.assertEqual(engines.EFFORTS, {"low": OFF_ON(False, False, False), "medium": {}, "high": OFF_ON(True, True, True)})
        self.assertEqual(engines.BY_DEFAULT, OFF_ON(True, False, False))

    def test_every_word_of_the_file_has_its_text_in_each_language(self):
        for code in lang.languages():
            texts = lang.read(code)["texts"]
            for station in self.data["stations"].values():
                for level in LEVELS:
                    for setting in ("context", "angle", "join"):
                        self.assertIn(f"engine.{setting}.{station[level][setting]}", texts, code)

    def test_a_setting_whose_agent_does_not_exist_names_the_feature_that_builds_it(self):
        waits = {(n, level): s[level]["waits"] for n, s in self.data["stations"].items() for level in LEVELS if "waits" in s[level]}
        self.assertEqual(waits, {("tests", "medium"): "F138", ("plan", "high"): "F205", ("tests", "high"): "F205", ("code", "high"): "F205"})


class EngineTest(unittest.TestCase):
    setUp, tearDown, run_flow = test_flow.FlowTest.setUp, test_flow.FlowTest.tearDown, test_flow.FlowTest.run_flow
    direct, set_states, cfg_with = test_flow.FlowTest.direct, test_flow.FlowTest.set_states, test_flow.FlowTest.cfg_with

    def engine(self, *args):
        return {r["station"]: r for r in json.loads(self.run_flow("--engine", "--json", *args))["stations"]}

    def many(self, *args):
        return {name: r["many"] for name, r in self.engine(*args).items()}

    def refused(self, *args):
        before = (self.dir / ".claude" / "flow.json").read_bytes()
        out = subprocess.run([sys.executable, str(test_flow.SCRIPT), *args], cwd=self.dir, capture_output=True)
        said = out.stderr.decode("utf-8")
        self.assertNotEqual(out.returncode, 0, args)
        self.assertNotIn("Traceback", said)
        self.assertEqual((self.dir / ".claude" / "flow.json").read_bytes(), before)
        self.assertFalse((self.dir / ".claude" / "flow-ledger.jsonl").exists(), "nothing written")
        return said

    def test_high_attack_in_low_opens_two_attacks_in_that_call_and_the_next_opens_none(self):
        self.cfg_with(effort="low")
        raised = self.engine("--high", "attack")
        self.assertEqual((raised["attack"]["many"], raised["attack"]["agents"]), (2, "high"))
        self.assertEqual((raised["check"]["many"], raised["check"]["agents"]), (0, None), "one station, not the engine")
        self.assertEqual(self.many()["attack"], 0)
        self.assertEqual(json.loads((self.dir / ".claude" / "flow.json").read_text())["effort"], "low")

    def test_each_effort_runs_what_it_ran_before(self):
        today = {"low": (0, 0, None), "medium": (1, 0, None), "high": (2, 1, "high")}
        for level, (attack, check, agents) in today.items():
            with self.subTest(level):
                rows = self.engine("--effort", level)
                self.assertEqual((rows["attack"]["many"], rows["check"]["many"], rows["attack"]["agents"]), (attack, check, agents))
        self.assertEqual(self.engine()["attack"]["core"], 2, "a file of `core` takes two angles")

    def test_a_flag_typed_or_kept_turns_a_station_on_or_off_whatever_the_effort(self):
        self.assertEqual(self.many("--effort", "low", "--flags", "hostile")["attack"], 1)
        self.assertEqual(self.many("--flags", "verify")["check"], 1)
        self.assertIsNone(self.engine("--flags", "verify")["check"]["agents"], "only high opens them with more load")
        self.assertEqual(self.many("--effort", "high", "--flags", "no-hostile")["attack"], 0)
        self.cfg_with(flags={"hostile": False})
        self.assertEqual(self.many()["attack"], 0)
        self.assertEqual(self.many("--high", "attack")["attack"], 2, "typed wins over kept")

    def test_a_setting_not_built_yet_is_said_and_the_one_of_today_runs(self):
        rows = self.engine("--effort", "high")
        self.assertEqual([(rows[s]["many"], rows[s]["waits"]) for s in ("plan", "tests", "code")], [(1, "F205")] * 3)
        self.assertEqual(rows["tests"]["context"], "with_code")
        self.assertEqual((self.engine()["tests"]["many"], self.engine()["tests"]["waits"]), (1, "F138"))
        self.assertIn("ainda não construído (F205)", self.run_flow("--engine", "--effort", "high"))
        for station in ("plan", "tests", "code"):
            said = self.refused("--engine", "--high", station)
            self.assertIn(f"`{station}`", said)
            self.assertIn("F205", said)

    def test_a_station_nobody_knows_is_refused_by_name(self):
        for call in (("--engine",), ("--auto",), ("--ledger", "HEAD", "--ids", "F1"), ("--next",)):
            said = self.refused(*call, "--high", "atack")
            self.assertIn("`atack`", said)
            self.assertIn("plan, tests, code, attack, check", said)

    def test_it_is_never_kept_and_never_contradicts_a_flag_of_the_same_call(self):
        self.assertIn("`--high attack` vale só na chamada", self.refused("--config", "--high", "attack"))
        self.assertIn("--no-hostile", self.refused("--engine", "--flags", "no-hostile", "--high", "attack"))

    def test_it_goes_on_to_the_feature_and_into_the_ledger(self):
        self.direct()
        self.cfg_with(effort="low")
        self.set_states(F2="dev", F3="todo", F4="todo")
        run = json.loads(self.run_flow("--auto", "--high", "attack"))["run"]
        self.assertTrue(run.endswith(" --high attack"), run)
        self.assertNotIn("--no-hostile", run)
        self.assertIn("--no-hostile", json.loads(self.run_flow("--auto"))["run"], "the next call is low again")
        line = lambda *a: json.loads(self.run_flow("--ledger", "HEAD", "--ids", "F1", *a).splitlines()[0])
        both = line("--high", "attack", "--high", "check")
        self.assertEqual((both["effort"], both["flags"], both["high"]), ("low", ["verify", "hostile"], ["attack", "check"]))
        self.assertEqual(line()["high"], [])


class SkillTest(unittest.TestCase):
    def test_the_skills_obey_the_file_and_do_not_repeat_its_numbers(self):
        text = " ".join((FLOW.parent / "feature" / "SKILL.md").read_text(encoding="utf-8").split())
        for said in ("FLOW --engine", "--high <station>", "raises no station by itself"):
            self.assertTrue(said in text, said)
        contract = " ".join((FLOW / "contract.md").read_text(encoding="utf-8").split())
        for said in ("`engines.json`", "`flow.py --engine", "never kept", "not built yet"):
            self.assertTrue(said in contract, said)


if __name__ == "__main__":
    unittest.main()
