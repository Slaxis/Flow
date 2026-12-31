"""F192: each turn is kept as state before, action, what Flow had recommended, state after, and the reward of its hand test."""
import json
import subprocess
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_flow  # noqa: E402

sys.path.insert(0, str(test_flow.SCRIPT.parent))
from turn import history  # noqa: E402

SKILLS = test_flow.SCRIPT.parents[2]
CANON = {"module_cycles": 0, "propagation_cost": 0.05, "complexity_excess_over_10": 50}


def batch(version, ids, **more):
    return {"kind": "feature", "version": version, "ids": ids, "mode": "auto", "effort": "medium", "flags": ["hostile"], **more}


def notes(version, approve=1, expand=0, correct=0):
    return {"kind": "notes", "version": version, "approve": approve, "expand": expand, "correct": correct}


class ReadTest(unittest.TestCase):
    """Reading alone: lines of a ledger in, turns out."""

    def test_a_turn_of_the_past_is_read_back_and_what_it_lacks_is_said_never_guessed(self):
        old = {"kind": "feature", "version": "0.1.0", "ids": ["F1", "F2"], "canon": CANON, "cost": {"energy": 600_000}}
        turn, = history.turns([old, notes("0.1.0", approve=3, correct=1)])
        self.assertEqual(turn["after"], {"canon": CANON})
        self.assertEqual((turn["action"]["ids"], turn["action"]["leap"], turn["energy"]), (["F1", "F2"], 2, 600_000))
        self.assertEqual((turn["reward"]["S"], turn["reward"]["version"], turn["reward"]["moved"]), (0.75, "0.1.0", None))
        self.assertEqual((turn["before"], turn["recommended"], turn["followed"]), (None, None, None))
        self.assertEqual(turn["missing"], ["before", "recommended", "how"])

    def test_the_reward_is_of_the_first_hand_test_that_had_the_batch(self):
        lines = [notes("0.2.0"), batch("0.2.0", ["F1"]), notes("0.1.9", correct=5), notes("0.2.0", approve=0), notes("0.2.1", correct=1),
                 notes("0.2.2"), batch("0.2.3", ["F2"])]
        first, last = history.turns(lines)
        self.assertEqual((first["reward"]["version"], first["reward"]["S"]), ("0.2.1", 0.5),
                         "not the test before it, nor one of an older version, nor one with only questions")
        self.assertIsNone(last["reward"])
        self.assertIn("reward", last["missing"])

    def test_the_batches_of_one_test_share_it_and_it_is_shared_out_by_nobody(self):
        found = history.turns([batch("0.1.1", ["F1"]), batch("0.1.2", ["F2"]), notes("0.1.2", approve=2)])
        self.assertEqual([(t["reward"]["S"], t["reward"]["shared"]) for t in found], [(1.0, 2), (1.0, 2)])

    def test_a_batch_that_was_not_in_dev_waits_for_the_line_that_merged_it(self):
        built = batch("0.2.0", ["F1"], after={"landed": False})
        merged = batch("0.2.1", ["F1"], after={"landed": True})
        self.assertIsNone(history.turns([built, notes("0.2.0")])[0]["reward"], "that test never had it")
        both = history.turns([built, notes("0.2.0"), merged, notes("0.2.1", correct=1)])
        self.assertEqual([(t["reward"]["version"], t["reward"]["shared"]) for t in both], [("0.2.1", 1)] * 2, "two lines, one batch")

    BUILT, MERGED = {"after": {"landed": False}}, {"after": {"landed": True}}

    def test_a_batch_merged_in_parts_is_judged_by_the_first_test_that_had_all_of_it(self):
        built = batch("0.2.0", ["F1", "F2"], **self.BUILT)
        half = [built, batch("0.2.1", ["F2"], **self.MERGED), notes("0.2.1")]
        self.assertIsNone(history.turns(half)[0]["reward"], "F1 was not there")
        whole = history.turns([*half, batch("0.2.2", ["F1", "F9"], **self.MERGED), notes("0.2.2", correct=1)])
        self.assertEqual([t["reward"]["version"] for t in whole], ["0.2.2", "0.2.1", "0.2.2"])

    def test_the_test_is_shared_by_batches_and_not_by_lines(self):
        shared = lambda *lines: [t["reward"]["shared"] for t in history.turns([*lines, notes("0.3.0")])]
        one, two = (batch("0.2.0", [i], **self.BUILT) for i in ("F1", "F2"))
        merge = lambda *ids: batch("0.2.1", list(ids), **self.MERGED)
        self.assertEqual(shared(one, two, merge("F1", "F2")), [2, 2, 2], "two built apart, merged by one line")
        self.assertEqual(shared(one, two, merge("F1"), merge("F2")), [2] * 4)
        self.assertEqual(shared(batch("0.2.0", ["F1", "F2"], **self.BUILT), merge("F1"), merge("F2")), [1] * 3, "one, merged in parts")
        self.assertEqual(shared(one, merge("F1", "F9")), [2, 2], "F9 has no line of when it was built, and is another")
        self.assertEqual(shared(one, merge("F1"), merge("F1")), [2, 2, 2], "built again, straight in dev: another batch")
        self.assertEqual(shared(merge(), merge()), [2, 2], "a line with no id is a batch too")

    def test_the_part_that_was_tested_first_counts_in_that_test(self):
        found = history.turns([batch("0.2.0", ["F1", "F2"], **self.BUILT), batch("0.2.1", ["F1"], **self.MERGED), batch("0.2.1", ["F3"]),
                               notes("0.2.1"), batch("0.2.2", ["F2"], **self.MERGED), notes("0.2.2")])
        self.assertEqual([t["reward"]["shared"] for t in found], [1, 2, 2, 1])

    def test_a_batch_with_no_id_says_nothing_of_what_was_built(self):
        said = {"skill": "/feature", "kind": "build", "ids": ["F1", "F2"]}
        turn, = history.turns([batch("0.1.0", [], recommended=said, after={"landed": None}), notes("0.1.0")])
        self.assertEqual((turn["followed"], turn["reward"]), (None, None))
        self.assertIn("reward", turn["missing"])
        self.assertIsNotNone(history.turns([batch("0.1.0", []), notes("0.1.0")])[0]["reward"], "a line written before `landed`")

    def test_ids_that_are_no_text_are_ids_the_line_does_not_have(self):
        found = history.turns([batch("0.1.0", [3, ["F1"], "F2"], recommended={"skill": "/feature", "ids": [4]}), batch("0.1.0", [5])])
        self.assertEqual([t["action"]["ids"] for t in found], [["F2"], []])
        self.assertIsNone(found[0]["followed"])
        self.assertIn("| F2 ", "\n".join(history.table("x", found)))

    def test_what_was_chosen_is_told_from_what_was_recommended(self):
        said = {"skill": "/feature", "kind": "build", "ids": ["F1", "F2"]}
        followed = lambda ids, rec: history.turns([batch("0.1.0", ids, recommended=rec)])[0]["followed"]
        self.assertTrue(followed(["F1"], said), "the first of what was recommended")
        self.assertFalse(followed(["F1", "F9"], said))
        self.assertFalse(followed(["F1"], {"skill": None, "kind": "test", "ids": None}))
        self.assertIsNone(followed(["F1"], {"skill": "/feature", "kind": "build", "ids": None}), "it named no feature")

    def test_the_canon_that_moved_is_one_part_of_the_reward_and_the_parts_are_never_summed(self):
        worse = {**CANON, "complexity_excess_over_10": 175}
        turn, = history.turns([batch("0.1.0", ["F1"], before={"canon": CANON, "S": None}, canon=worse, cost={"energy": 5}), notes("0.1.0")])
        self.assertAlmostEqual(turn["reward"]["moved"], -0.5 * 3 / 11, places=3)
        self.assertEqual(set(turn["reward"]), {"version", "S", "approve", "expand", "correct", "shared", "moved", "energy"})

    def test_a_field_broken_by_hand_is_a_field_that_is_missing(self):
        turn, = history.turns([batch("0.1.0", ["F1"], before="x", recommended=3, after=[], canon="y", cost="z")])
        self.assertEqual(turn["missing"], ["before", "recommended", "energy", "after", "reward"])


class LedgerTest(unittest.TestCase):
    setUp, tearDown, run_flow = test_flow.FlowTest.setUp, test_flow.FlowTest.tearDown, test_flow.FlowTest.run_flow
    direct, set_states, cfg_with = test_flow.FlowTest.direct, test_flow.FlowTest.set_states, test_flow.FlowTest.cfg_with

    def close(self, *args, ok=True):
        out = subprocess.run([sys.executable, str(test_flow.SCRIPT), "--ledger", "HEAD", "--ids", "F3", *args], cwd=self.dir, capture_output=True)
        self.assertEqual(out.returncode == 0, ok, out.stderr.decode("utf-8"))
        self.assertNotIn("Traceback", out.stderr.decode("utf-8"))
        self.said = out.stderr.decode("utf-8")
        return json.loads(out.stdout.decode("utf-8").splitlines()[0]) if ok else None

    def turns(self):
        return json.loads(self.run_flow("--turns", "--json"))["turns"]

    def test_a_batch_and_its_hand_test_give_one_complete_turn(self):
        self.direct()
        self.set_states(F2="dev", F3="todo", F4="todo")
        self.run_flow("--save", "start.json")
        self.set_states(F2="dev", F3="dev", F4="todo")
        line = self.close("--since", "start.json", "--effort", "low", "--high", "attack", "--model", "m")
        self.assertEqual(self.said, "")
        self.assertEqual(line["recommended"], {"skill": "/feature", "kind": "build", "ids": ["F3", "F4"]})
        self.assertEqual((line["before"]["piles"]["todo"], line["after"]["piles"]["todo"]), (3, 2))
        self.assertTrue(line["after"]["landed"])
        ledger = self.dir / ".claude" / "flow-ledger.jsonl"
        kept = ledger.read_bytes()
        self.assertIsNone(self.turns()[0]["reward"])
        self.run_flow("--notes", "0.2.0", "--fates", "aprovou=1,entrou=1", "--kinds", "correção=1")
        self.assertTrue(ledger.read_bytes().startswith(kept), "a line once written is never edited")
        turn, = self.turns()
        self.assertEqual((turn["action"]["effort"], turn["action"]["high"], turn["action"]["leap"], turn["followed"]), ("low", ["attack"], 1, True))
        self.assertEqual((turn["reward"]["S"], turn["reward"]["correct"]), (0.5, 1))
        self.assertEqual(turn["missing"], ["energy"], "no session of the agent to read in a test")

    def test_the_state_before_has_what_flow_knew_when_the_batch_started(self):
        ledger = self.dir / ".claude" / "flow-ledger.jsonl"
        ledger.write_text("".join(json.dumps(l) + "\n" for l in (
            {"kind": "canon", "release": "Um", "version": "0.1.0", "at": "2026-01-01T00:00:00+00:00", "summary": {**CANON, "complexity_excess_over_10": 300}},
            {**notes("0.1.0", approve=1, correct=1), "notes": 2, "fates": {"approved": 1, "added": 1}})), encoding="utf-8")
        self.run_flow("--save", "start.json")
        before = json.loads((self.dir / "start.json").read_text(encoding="utf-8"))["start"]["state"]
        self.assertEqual((before["S"], before["canon"]["complexity_excess_over_10"]), (0.5, 300))
        self.assertEqual((before["level"], before["urgency"]["complexity_excess_over_10"]), (3, 3.0))
        self.assertGreater(before["q"], 0.3)
        self.assertEqual(before["piles"]["built"], 1)

    def test_with_no_start_the_line_is_written_and_what_it_lacks_is_said(self):
        line = self.close()
        self.assertNotIn("before", line)
        self.assertIn("--since", self.said)
        self.assertIn("before", self.turns()[0]["missing"])
        self.assertIn("estado de antes", self.run_flow("--turns"))

    def test_a_start_already_used_by_another_batch_is_of_no_other(self):
        self.run_flow("--save", "start.json")
        self.assertIn("before", self.close("--since", "start.json"))
        self.assertNotIn("before", self.close("--since", "start.json"))
        self.assertIn("--since", self.said)

    def test_only_the_line_that_used_a_start_closes_it(self):
        self.run_flow("--save", "one.json")
        self.run_flow("--save", "two.json")
        self.run_flow("--ledger", "HEAD", "--ids", "F2")
        self.assertIn("before", self.close("--since", "one.json"), "the line of another batch, with no start, closed nothing")
        line = self.close("--since", "two.json")
        self.assertIn("before", line, "nor did one that used another start")
        self.assertEqual(line["started"], json.loads((self.dir / "two.json").read_text(encoding="utf-8"))["start"]["at"])
        for used in ("one.json", "two.json"):
            self.assertNotIn("before", self.close("--since", used))

    def test_the_start_of_another_project_stays_out_of_the_line_and_is_said_by_name(self):
        self.run_flow("--save", "start.json")
        kept = json.loads((self.dir / "start.json").read_text(encoding="utf-8"))
        self.assertEqual(kept["start"]["project"], "Test")
        kept["start"]["project"] = "The bakery"
        (self.dir / "start.json").write_text(json.dumps(kept), encoding="utf-8")
        line = self.close("--since", "start.json")
        self.assertEqual({"before", "started", "recommended"} & set(line), set())
        self.assertIn("The bakery", self.said)
        self.assertNotIn("Traceback", self.said)
        del kept["start"]["project"]
        (self.dir / "start.json").write_text(json.dumps(kept), encoding="utf-8")
        self.assertNotIn("before", self.close("--since", "start.json"), "one that names no project is of nobody")

    def test_a_start_that_cannot_be_read_writes_nothing(self):
        (self.dir / "half.json").write_text("{", encoding="utf-8")
        for wrong in ("none.json", "half.json", "git:HEAD"):
            self.close("--since", wrong, ok=False)
        self.assertFalse((self.dir / ".claude" / "flow-ledger.jsonl").exists())
        (self.dir / "old.json").write_text(json.dumps({"start": 3}), encoding="utf-8")
        self.assertNotIn("before", self.close("--since", "old.json"), "a file of an older Flow has no start")

    def test_no_word_of_the_plan_reaches_the_line(self):
        self.run_flow("--save", "start.json")
        line = json.dumps(self.close("--since", "start.json"), ensure_ascii=False)
        for words in ("the third", "Second", "<"):
            self.assertNotIn(words, line)

    def test_a_hand_test_whose_counts_are_no_numbers_is_left_out_and_stops_nothing(self):
        ledger, good = self.dir / ".claude" / "flow-ledger.jsonl", {**notes("0.1.0"), "notes": 1, "fates": {"approved": 1}}
        for broken in ({"notes": "1"}, {"notes": None}, {"fates": {"approved": "1"}}, {"fates": ["approved"]}):
            with self.subTest(broken):
                ledger.write_text("".join(json.dumps(l) + "\n" for l in ({**good, **broken}, good)), encoding="utf-8")
                self.run_flow("--save", "start.json")
                self.assertIn("before", self.close("--since", "start.json"))
                self.assertIn("do histórico", self.run_flow(), "the header says a line was left out")
        ledger.write_text(json.dumps({**batch("0.1.0", ["F1"]), "notes": "a word of the author"}) + "\n", encoding="utf-8")
        self.assertEqual(len(self.turns()), 1, "only a hand test counts its notes")

    def test_the_line_of_a_batch_with_no_id_does_not_say_it_landed(self):
        out = json.loads(self.run_flow("--ledger", "HEAD").splitlines()[0])
        self.assertIsNone(out["after"]["landed"])

    def test_a_feature_the_checklist_has_and_the_backlog_does_not_lands_by_the_checklist(self):
        for state, landed in (("dev", True), ("built", False)):
            self.set_states(F2="dev", F3="dev", F77=state)
            line = json.loads(self.run_flow("--ledger", "HEAD", "--ids", "F3,F77").splitlines()[0])
            self.assertIs(line["after"]["landed"], landed)

    def test_with_nothing_kept_it_says_so(self):
        self.assertIn("nenhuma volta", self.run_flow("--turns"))


class SkillTest(unittest.TestCase):
    def test_the_skill_gives_the_ledger_the_start_of_the_batch(self):
        text = " ".join((SKILLS / "feature" / "SKILL.md").read_text(encoding="utf-8").split())
        self.assertIn("--since <scratchpad>/flow.json", text[text.index("16. **The ledger:**"):text.index("17. **The report,**")])
        self.assertIn("`flow.py --turns [--json]`", (SKILLS / "flow" / "contract.md").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
