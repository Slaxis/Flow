"""F3: the real cost of a batch, read from the sessions of the agent, and the energy by mode and effort."""
import datetime as dt
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

SCRIPT = Path(__file__).resolve().parents[1] / "skills" / "flow" / "scripts" / "flow.py"
NOW = dt.datetime.now(dt.timezone.utc)


def said(minutes_ago, i, out=100, read=0, write=0, w5=0, fresh=0, model="claude-opus-5-5"):
    """One answer as the agent's session keeps it."""
    at = (NOW - dt.timedelta(minutes=minutes_ago)).isoformat(timespec="milliseconds").replace("+00:00", "Z")
    return json.dumps({"type": "assistant", "timestamp": at, "message": {
        "id": i, "model": model, "content": "a secret of the author", "usage": {
            "input_tokens": fresh, "output_tokens": out, "cache_read_input_tokens": read,
            "cache_creation_input_tokens": write + w5,
            "cache_creation": {"ephemeral_1h_input_tokens": write, "ephemeral_5m_input_tokens": w5}}}})


class EnergyTest(unittest.TestCase):
    def setUp(self):
        sys.path.insert(0, str(SCRIPT.parent))
        from sources import lang
        lang.use("pt")  # these tests read the Portuguese of Flow (T80)
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name).resolve() / "repo"
        self.agent = Path(tmp.name).resolve() / "agent"
        (self.dir / ".claude").mkdir(parents=True)
        (self.dir / "docs").mkdir()
        self.cfg = {"title": "Test", "ids": "F", "version": "version.txt", "mode": "semi", "language": "pt"}
        self.config()
        (self.dir / "version.txt").write_text("0.1.0\n")
        (self.dir / "docs" / "ROADMAP.md").write_text("| Id | Item | Release |\n|---|---|---|\n| F1 | one | |\n")
        when = (NOW - dt.timedelta(minutes=60)).isoformat()
        env = dict(os.environ, GIT_AUTHOR_DATE=when, GIT_COMMITTER_DATE=when)
        for args in (["init", "-q", "-b", "main"], ["config", "user.email", "t@t"], ["config", "user.name", "t"],
                     ["add", "-A"], ["commit", "-qm", "base"]):
            subprocess.run(["git", *args], cwd=self.dir, check=True, capture_output=True, env=env)
        self.sessions = self.agent / "projects" / re.sub(r"[^A-Za-z0-9]", "-", str(self.dir))

    def config(self, **more):
        (self.dir / ".claude" / "flow.json").write_text(json.dumps({**self.cfg, **more}))

    def session(self, *lines, agent=None):
        path = self.sessions / ("s1/subagents/" + agent if agent else "s1") if agent else self.sessions / "s1"
        path = path.with_name(path.name + ".jsonl")
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("a", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")

    def flow(self, *args):
        out = subprocess.run([sys.executable, str(SCRIPT), *args], cwd=self.dir, capture_output=True, encoding="utf-8",
                             env=dict(os.environ, CLAUDE_CONFIG_DIR=str(self.agent), PYTHONIOENCODING="utf-8"))
        self.assertEqual(out.returncode, 0, out.stderr)
        return out.stdout

    def ledger(self, *more):
        self.printed = self.flow("--ledger", "HEAD", "--ids", "F1", *more)
        return json.loads((self.dir / ".claude" / "flow-ledger.jsonl").read_text(encoding="utf-8").splitlines()[-1])

    def test_the_real_cost_of_a_batch_is_read_from_the_sessions_main_and_agents_apart(self):
        self.session(said(30, "a", out=10, read=1000, write=20, w5=4, fresh=2), said(20, "b", out=5))
        self.session(said(25, "c", out=7, read=300), agent="agent-1")
        cost = self.ledger()["cost"]
        self.assertEqual(cost["main"], {"claude-opus-5-5": {"in": 2, "w5": 4, "w1h": 20, "read": 1000, "out": 15}})
        self.assertEqual(cost["agents"], {"claude-opus-5-5": {"in": 0, "w5": 0, "w1h": 0, "read": 300, "out": 7}})
        self.assertEqual(cost["opened"], 1)

    def test_an_answer_written_in_several_lines_counts_once(self):
        self.session(said(30, "a", out=3), said(30, "a", out=10), said(30, "a", out=10))
        self.assertEqual(self.ledger()["cost"]["main"]["claude-opus-5-5"]["out"], 10)

    def test_the_energy_weighs_each_kind_of_token_by_what_the_model_charges_for_it(self):
        self.session(said(30, "a", out=1000, read=100000, write=1000, w5=1000, fresh=1000))
        self.assertEqual(self.ledger()["cost"]["energy"], 1000 + 1250 + 2000 + 5000 + 5000)  # opus 5.5 reads at 0.05
        (self.dir / ".claude" / "flow-ledger.jsonl").unlink()
        (self.sessions / "s1.jsonl").unlink()
        self.session(said(30, "b", out=0, read=100000, model="a-model-not-in-the-table"))
        self.assertEqual(self.ledger()["cost"]["energy"], 10000)

    def test_the_name_of_a_model_finds_its_weight_with_a_date_or_a_provider_around_it(self):
        sys.path.insert(0, str(SCRIPT.parent))
        from ledger import energy
        read = lambda model: energy.energy({model: {"in": 0, "w5": 0, "w1h": 0, "read": 1000, "out": 0}})
        for model, weight in (("claude-opus-5-6", 50), ("claude-sonnet-5-6", 50), ("claude-opus-5-6[1m]", 50),
                              ("us.anthropic.claude-opus-5-5-v1:0", 50), ("claude-fable-5-2", 25), ("claude-opus-5", 100),
                              ("claude-opus-4-20250514", 100), ("claude-haiku-4-5-20251001", 100)):
            self.assertAlmostEqual(read(model), weight, msg=model)
            self.assertEqual(energy.unweighed({"main": {model: {}}, "agents": {}}), [], model)
        self.assertEqual(energy.unweighed({"main": {"claude-opus-5-7": {}}, "agents": {"other": {}}}, None), ["claude-opus-5-7", "other"],
                         "a model of tomorrow is not taken for the one before it")

    def test_a_weight_put_right_corrects_the_lines_before_it_and_leaves_the_file_as_it_is(self):
        path = self.dir / ".claude" / "flow-ledger.jsonl"
        tokens = lambda read: {"in": 0, "w5": 0, "w1h": 0, "read": read, "out": 0}
        kept = json.dumps({"kind": "feature", "mode": "semi", "effort": "medium", "ids": ["F1"], "cost": {
            "energy": 3000000, "agents_energy": 1000000, "talk": 7,
            "main": {"claude-opus-5-6": tokens(20000000)}, "agents": {"claude-opus-5-6": tokens(10000000)}}}) + "\n"
        path.write_text(kept, encoding="utf-8")
        out = self.flow("--energy")
        self.assertIn("| `semi` | — | 1.5M · 1 | — |", out)
        self.assertNotIn("sem peso", out)
        self.assertEqual(path.read_text(encoding="utf-8"), kept)
        path.write_text(kept.replace("opus-5-6", "opus-9-1"), encoding="utf-8")
        self.assertIn("⚠️ sem peso próprio, na conta pelo peso comum: claude-opus-9-1.", self.flow("--energy"))
        path.write_text(kept.replace("20000000", '"many"'), encoding="utf-8")
        self.assertIn("3.0M · 1", self.flow("--energy"), "tokens it cannot read: the number of the day stands")

    def test_a_release_that_closes_names_the_model_it_has_no_weight_for(self):
        self.session(said(30, "a", read=1_000_000, model="claude-opus-9-1"))
        self.ledger("--kind", "release")
        self.assertIn("⚡ 100k · 0 min · ⚠️ sem peso: claude-opus-9-1", self.printed)

    def test_the_talk_before_the_batch_is_kept_apart_and_nothing_counts_twice(self):
        self.session(said(90, "old", out=1))
        self.ledger()
        path = self.dir / ".claude" / "flow-ledger.jsonl"
        line = json.loads(path.read_text(encoding="utf-8"))
        line["at"] = (NOW - dt.timedelta(minutes=80)).isoformat()
        path.write_text(json.dumps(line) + "\n", encoding="utf-8")
        self.session(said(70, "talk", out=20), said(50, "build", out=3))
        again = self.ledger()["cost"]
        self.assertEqual((again["energy"], again["talk"]), (15, 100))
        self.assertNotIn("cost", self.ledger(), "nothing was said since the last line")

    def test_the_ledger_keeps_the_mode_and_the_effort_of_the_batch(self):
        line = self.ledger()
        self.assertEqual((line["mode"], line["effort"], line["flags"]), ("semi", "medium", ["hostile"]))
        line = self.ledger("--effort", "high")
        self.assertEqual((line["effort"], line["flags"]), ("high", ["subagents", "verify", "hostile"]))

    def test_the_ledger_keeps_the_size_of_the_skills_that_built_it(self):
        words = sum(len(f.read_text(encoding="utf-8")) for f in SCRIPT.parents[2].rglob("*.md"))
        self.assertEqual(self.ledger()["skills_tokens"], words // 4)

    def test_with_no_session_to_read_the_line_has_no_cost_and_says_so(self):
        self.assertNotIn("cost", self.ledger())
        self.assertIn("| ⚡ | Energia | não medida", self.printed)

    def test_a_broken_session_never_stops_the_ledger(self):
        self.session("{broken", '["usage"]', '{"type": "assistant", "usage": 1, "message": null}',
                     '{"type": "assistant", "timestamp": "x", "message": {"id": "z", "usage": {}}}',
                     '{"type": "assistant", "timestamp": "2026-01-01T00:00:00", "message": {"id": [], "usage": {"output_tokens": "9"}}}',
                     said(10, "ok", out=1))
        self.assertEqual(self.ledger()["cost"]["energy"], 5)

    def test_nothing_that_was_said_reaches_the_ledger(self):
        self.session(said(30, "a"))
        self.ledger()
        self.assertNotIn("secret", self.printed + (self.dir / ".claude" / "flow-ledger.jsonl").read_text(encoding="utf-8"))

    def test_the_energy_table_crosses_the_mode_and_the_effort_per_feature(self):
        path = self.dir / ".claude" / "flow-ledger.jsonl"
        line = lambda mode, effort, energy, ids, **k: json.dumps(
            {"kind": "feature", "mode": mode, "effort": effort, "ids": ids, "cost": {"energy": energy, "talk": 0}, **k})
        path.write_text("\n".join([line("semi", "low", 900000, ["F1", "F2", "F3"]), line("semi", "low", 1100000, ["F4"]),
                                   line("auto", "high", 2000000, ["F5"]),
                                   json.dumps({"kind": "feature", "ids": ["F6"]})]) + "\n", encoding="utf-8")
        out = self.flow("--energy")
        self.assertIn("| `semi` | 500k · 4 | — | — |", out)
        self.assertIn("| `auto` | — | — | 2.0M · 1 |", out)
        self.assertIn("1 lote sem custo medido", out)

    def test_with_nothing_measured_the_table_says_how_it_starts(self):
        self.assertIn("nada medido ainda", self.flow("--energy"))

    def test_the_answer_that_calls_the_ledger_counts_in_one_line_only(self):
        sys.path.insert(0, str(SCRIPT.parent))
        from health import scoreboard
        from project.project import Project
        called = (NOW - dt.timedelta(minutes=10)).replace(microsecond=700_000)

        def line(at):
            clock = type("Clock", (dt.datetime,), {"now": classmethod(lambda cls, tz=None: at.astimezone(tz))})
            with mock.patch.object(scoreboard.dt, "datetime", clock), \
                    mock.patch.dict(os.environ, CLAUDE_CONFIG_DIR=str(self.agent)):
                return scoreboard.ledger(Project(self.dir, self.dir / ".claude" / "flow.json"), {"version": "0.1.0"},
                                         "HEAD", ["F1"], "", "", "release")

        def answer(i, at, out):
            d = json.loads(said(0, i, out=out))
            self.session(json.dumps({**d, "timestamp": at.isoformat()}))

        answer("calls", called - dt.timedelta(milliseconds=400), 100)
        self.assertEqual(line(called)["cost"]["energy"], 500)
        answer("next", called + dt.timedelta(minutes=2), 1)
        self.assertEqual(line(called + dt.timedelta(minutes=3))["cost"]["energy"], 5)

    def test_a_feature_built_and_then_merged_is_one_feature(self):
        line = lambda energy: json.dumps({"kind": "feature", "mode": "semi", "effort": "medium", "ids": ["F1"],
                                          "cost": {"energy": energy, "talk": 0}})
        (self.dir / ".claude" / "flow-ledger.jsonl").write_text(line(1000000) + "\n" + line(200000) + "\n")
        self.assertIn("| `semi` | — | 1.2M · 1 | — |", self.flow("--energy"))

    def test_a_session_of_another_folder_with_the_same_name_there_is_not_counted(self):
        # my-repo and my_repo keep their sessions in one folder; each says where it was opened
        opened = lambda line, cwd: json.dumps({**json.loads(line), "cwd": str(cwd)})
        self.sessions = self.sessions.with_name(self.sessions.name.replace("-repo", "-my-repo"))
        self.dir = self.dir.rename(self.dir.with_name("my-repo"))
        self.session(opened(said(30, "mine", out=1), self.dir), opened(said(29, "moved", out=1), self.dir / "src"))
        self.sessions.joinpath("s1.jsonl").rename(self.sessions / "s0.jsonl")
        self.session(opened(said(20, "theirs", out=1000), self.dir.with_name("my_repo")))
        self.session(said(20, "agent of theirs", out=1000), agent="agent-1")
        self.assertEqual(self.ledger()["cost"]["energy"], 10)

    def test_answers_whose_counters_it_cannot_read_are_no_cost_of_zero(self):
        d = json.loads(said(30, "a"))
        d["message"]["usage"] = {"inputTokens": 900, "outputTokens": 4000}
        self.session(json.dumps(d))
        self.assertNotIn("cost", self.ledger())
        self.assertIn("| ⚡ | Energia | não medida", self.printed)

    def test_an_answer_a_forked_agent_repeats_is_of_the_session(self):
        self.session(said(30, "a", out=10))
        self.session(said(30, "a", out=10), said(20, "b", out=1), agent="agent-1")
        cost = self.ledger()["cost"]
        self.assertEqual((cost["energy"], cost["agents_energy"]), (55, 5))

    def test_the_counts_of_the_hostile_review_are_no_flag_whatever_the_order(self):
        for args in (["--flags", "verify", "--hostile", "bugs=1,old=2"], ["--hostile", "bugs=1,old=2", "--flags", "verify"],
                     ["--flags", "verify", "--effort", "high", "--hostile", "bugs=1,old=2"]):
            line = self.ledger(*args)
            self.assertEqual((line["hostile"]["bugs"], line["hostile"]["old"]), (1, 2), args)
            self.assertIn("verify", line["flags"])


if __name__ == "__main__":
    unittest.main()
