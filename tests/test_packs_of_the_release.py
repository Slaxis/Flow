"""F231: the packs of a release are rows of the plan. `/pack` proposes the cut, the author's yes writes it, and it stays as it is until
the release closes."""
import json
import random
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_flow  # noqa: E402

sys.path.insert(0, str(test_flow.SCRIPT.parent))
from pack import cut  # noqa: E402
from project.plan import Plan  # noqa: E402
from project.project import Project  # noqa: E402

PLAN = """# Plano

Uma linha do autor, com um | no meio.

## Releases

| Release | Packs | O que o autor vê |
|---|---|---|
{releases}
## Packs

| Id | Pack | Features | Release |
|---|---|---|---|
{packs}
## Backlog

| Id | Item | Release |
|---|---|---|
{items}"""


class Written(unittest.TestCase):
    """A project written by hand: its packs, its releases, and the state of each feature."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = Path(self.tmp.name)
        (self.dir / ".claude").mkdir()
        (self.dir / "docs").mkdir()
        self.road, self.check = self.dir / "docs/ROADMAP.md", self.dir / "docs/CHECKLIST.md"

    def write(self, features, packs=(), releases=(), mode="manual", feed="\n"):
        """`features`: F1 → (state, what it waits for); `packs`: (id, name, features, release); `releases`: (name, packs)."""
        (self.dir / ".claude/flow.json").write_text(json.dumps({"title": "T", "ids": "F", "language": "pt", "ship": "direct", "mode": mode,
                                                               "branches": {"integration": "dev"}}), encoding="utf-8")
        row = lambda *c: "| " + " | ".join(c) + " |\n"
        text = PLAN.format(releases="".join(row(n, p, "planned · x") for n, p in releases), packs="".join(row(*p) for p in packs),
                           items="".join(row(i, f"o item {i}", "") for i in features))
        self.road.write_bytes(text.replace("\n", feed).encode("utf-8"))
        self.check.write_text("| Id | Feature | Depende de | Estado | Prova |\n|---|---|---|---|---|\n"
                              + "".join(row(i, f"nome {i}", deps, state, "") for i, (state, deps) in features.items()), encoding="utf-8")

    def flow(self, *args, sent=None, ok=True):
        out = subprocess.run([sys.executable, str(test_flow.SCRIPT), *args], cwd=self.dir, capture_output=True,
                             input=json.dumps(sent).encode("utf-8") if sent is not None else b"")
        err = out.stderr.decode("utf-8")
        self.assertNotIn("Traceback", err)
        self.assertEqual(out.returncode == 0, ok, err)
        return (out.stdout.decode("utf-8") if ok else err).replace("\r\n", "\n")

    def propose(self, files, release="Barco", flags=(), **more):
        """What the skill does: the cut, then a story for each pack."""
        files = {i: f if isinstance(f, dict) else {"files": f} for i, f in files.items()}
        first = json.loads(self.flow("--pack", "-", sent={**files, **more}))
        told = [{**b, "icon": "🎵", "name": b["name"] or "Pack de " + b["ids"][0], "what": "o que é", "first": "a ordem", "end": "o fim de " + b["ids"][0],
                 "test": "faça X | veja Y"} for b in first["blocks"]]
        return self.flow("--pack", "-", *flags, sent={**files, **more, "release": release or first["release"], "sees": "o que muda", "blocks": told})

    def accept(self, *args, **more):
        self.propose(*args, **more)
        return self.flow("--pack", "yes")

    def packs(self):
        return Plan.load(Project(self.dir, self.dir / ".claude/flow.json"))["all_packs"]

    def set_state(self, i, state):
        text, n = re.subn(rf"(\| {i} \|[^|]*\|[^|]*\|) \w+ ", rf"\1 {state} ", self.check.read_text(encoding="utf-8"))
        self.assertEqual(n, 1)
        self.check.write_text(text, encoding="utf-8")


TODO = ("todo", "")


class MarkedAfterTheCutTest(Written):
    """F254: a feature marked after the yes as one that opens agents leaves the step of two packs, and every screen names what runs."""
    def test_the_table_and_the_pipeline_name_a_step_that_runs(self):
        for marked, first, then in (("F2", "P1", "P2"), ("F1", "P2", "P1")):
            with self.subTest(marked):
                self.write({"F1": TODO, "F2": TODO})
                self.accept({"F1": ["a"], "F2": ["b"]})
                self.assertIn("👉 `/pack [P1, P2]`", self.flow("--pack"), "the setup")
                text = self.check.read_text(encoding="utf-8")
                self.check.write_text(text.replace(f"| nome {marked} |  |", f"| nome {marked} | 🤖 abre agentes |"), encoding="utf-8")
                self.assertIn(f"👉 `/pack {first}`", self.flow("--pack"))
                self.assertIn(f"`/pack {first}`", self.flow("--pack", "A", ok=False))
                self.assertIn("--delegate", json.loads(self.flow("--pack", first))["run"])
                self.set_state("F1" if first == "P1" else "F2", "dev")
                self.assertIn(f"👉 `/pack {then}`", self.flow("--pack"))
                self.assertNotIn("--delegate", json.loads(self.flow("--pack", then))["run"])


class CutOfAReleaseTest(Written):
    def test_with_no_yes_nothing_of_the_plan_is_written(self):
        self.write({"F1": TODO, "F2": TODO})
        before = [self.road.read_bytes(), self.check.read_bytes()]
        out = self.propose({"F1": ["a"], "F2": ["b"]})
        self.assertIn("Nada foi para o plano ainda", out)
        self.assertIn("👉 `/pack yes`", out.splitlines()[-1])
        self.assertIn('P1 "Pack de F1" ainda não está no plano: `/pack yes`', self.flow("--pack", "P1", ok=False))
        self.assertEqual([self.road.read_bytes(), self.check.read_bytes()], before)

    def test_the_yes_writes_the_packs_the_release_and_the_stories_in_the_roadmap_and_nothing_else(self):
        self.write({"F1": TODO, "F2": TODO, "F3": TODO}, packs=[("P7", "Velho", "F9", "0.1.0 Um")], releases=[("0.1.0 Um", "P7")])
        before, check = self.road.read_text(encoding="utf-8").splitlines(), self.check.read_bytes()
        said = self.accept({"F1": ["a"], "F2": ["a"], "F3": ["b"]})
        self.assertIn("✅ 2 packs no plano, do release **Barco**", said)
        self.assertEqual(said.strip().splitlines()[-1], "👉 `/pack [P8, P9]`")
        after = self.road.read_text(encoding="utf-8").splitlines()
        self.assertEqual([line for line in after if line and line in before], [line for line in before if line], "every line that was there, in its place")
        for row in ("| P8 | Pack de F1 | F1, F2 | Barco |", "| P9 | Pack de F3 | F3 | Barco |", "| P8 | 🎵 | o que é | a ordem | o fim de F1 | faça X / veja Y |"):
            self.assertIn(row, after)
        self.assertRegex("\n".join(after), r"\|---\|---\|---\|\n\| Barco \| P8, P9 \| planned · \d{4}-\d\d-\d\d · o que muda \|\n\| 0\.1\.0 Um \|")
        self.assertLess(after.index("| P9 | Pack de F3 | F3 | Barco |"), after.index("## A história de cada pack"))
        self.assertLess(after.index("## A história de cada pack"), after.index("## Backlog"))
        self.assertEqual(self.check.read_bytes(), check)
        self.assertIn("nenhuma proposta espera", self.flow("--pack", "yes", ok=False), "once")

    def test_the_cut_stays_the_same_after_a_line_is_built_and_after_a_row_gets_a_finding(self):
        """Seen in this repo: three rows changed by one feature, and the pack just suggested would be refused."""
        self.write({f"F{n}": TODO for n in range(1, 6)})
        self.accept({"F1": ["a"], "F2": ["a"], "F3": ["b"], "F4": ["c"], "F5": ["c"]})
        packs, run = self.packs(), json.loads(self.flow("--pack", "P2"))
        self.set_state("F1", "dev"), self.set_state("F2", "dev")
        self.road.write_text(self.road.read_text(encoding="utf-8").replace("o item F3", "o item F3 · 2026-12-30: um achado da revisão"), encoding="utf-8")
        self.check.write_text(self.check.read_text(encoding="utf-8") + "\n| Id | Achado |\n|---|---|\n| F3 | outra tabela com o mesmo id |\n", encoding="utf-8")
        self.assertEqual(self.packs(), packs)
        self.assertEqual(json.loads(self.flow("--pack", "P2")), run)
        self.assertIn("já foi construído", self.flow("--pack", "P1", ok=False))

    def test_a_feature_leaves_the_pack_it_was_in_and_no_word_of_the_author_is_lost(self):
        self.write({"F1": TODO, "F2": TODO, "F3": TODO, "F4": ("dev", ""), "F5": TODO},
                   packs=[("P1", "Tudo", "F1, F3, F5", ""), ("P2", 'Som ([D] "quero som")', "F2", ""), ("P3", "Meio", "F4", "")])
        self.accept({"F1": ["a"], "F2": ["a"], "F3": ["b"], "F5": {"hold": "qual cor?"}})
        packs = self.packs()
        self.assertEqual({k: v["features"] for k, v in packs.items()}, {"P1": ["F5"], "P3": ["F4"], "P4": ["F1", "F2"], "P5": ["F3"]})
        self.assertEqual(packs["P4"]["name"], 'Pack de F1 (de P1; P2 Som ([D] "quero som"))')

    def test_the_rows_of_a_closed_release_stay_when_a_feature_it_left_behind_is_cut_again(self):
        """Seen in a real plan: dozens of features still open in packs of releases already closed."""
        self.write({"F1": TODO, "F2": ("dev", ""), "F3": TODO}, packs=[("P1", "Só", "F1", "0.1.0 Um"), ("P2", "Dois", "F2, F3", "0.1.0 Um")],
                   releases=[("0.1.0 Um", "P1, P2")])
        self.accept({"F1": ["a"], "F3": ["b"]})
        self.assertIn("| 0.1.0 Um | P1, P2 | planned · x |", self.road.read_text(encoding="utf-8"))
        self.assertEqual(self.packs()["P1"], {"name": "Só", "features": [], "release": "0.1.0 Um"})
        self.assertEqual([self.packs()[k]["name"] for k in ("P3", "P4")], ["Pack de F1 (de P1)", "Pack de F3 (de P2)"])

    def test_a_pack_that_only_the_row_of_a_closed_release_names_is_of_it(self):
        self.write({"F1": TODO, "F2": ("dev", "")}, packs=[("P1", "Um", "F1, F2", "")], releases=[("0.1.0 Velho", "P1")])
        self.accept({"F1": ["a"]})
        text = self.road.read_text(encoding="utf-8")
        self.assertIn("| 0.1.0 Velho | P1 |", text)
        self.assertIn("| Barco | P2 |", text)
        self.assertEqual(self.packs()["P1"], {"name": "Um", "features": ["F2"], "release": ""})

    def test_a_pack_for_later_left_with_none_goes_away_since_nothing_of_it_closed(self):
        self.write({"F1": TODO, "F2": TODO}, packs=[("P1", "Ideias", "F1, F2", "Depois da 1.0")], releases=[("Depois da 1.0", "P1")])
        self.accept({"F1": ["a"], "F2": ["b"]})
        self.assertEqual({k: v["name"] for k, v in self.packs().items()}, {"P2": "Pack de F1 (de P1 Ideias)", "P3": "Pack de F2 (de P1 Ideias)"})
        self.assertIn("| Depois da 1.0 | |", self.road.read_text(encoding="utf-8"))

    def test_a_block_that_is_already_a_pack_of_the_plan_keeps_its_id_and_its_name(self):
        self.write({"F1": TODO, "F2": TODO, "F3": ("dev", "")}, packs=[("P4", "Som bom ([D] \"assim\")", "F3, F2, F1", ""), ("P6", "Outro", "F3", "")])
        out = self.propose({"F1": ["a"], "F2": ["a"]})
        self.assertIn("**P4 🎵 Som bom** · 2 features", out)
        self.flow("--pack", "yes")
        self.assertEqual(self.packs()["P4"], {"name": 'Som bom ([D] "assim")', "features": ["F3", "F2", "F1"], "release": "Barco"})

    def test_two_packs_of_the_plan_with_one_short_name_do_not_lock_the_proposal(self):
        self.write({"F1": TODO, "F2": TODO, "F3": TODO}, [("P1", "Som (parte 1)", "F1", ""), ("P2", "Som (parte 2)", "F2", "")])
        self.propose({"F1": ["a"], "F2": ["b"], "F3": {"hold": "qual?"}})
        self.assertIn("2 packs", self.flow("--pack", "yes"))
        self.assertEqual([self.packs()[k]["name"] for k in ("P1", "P2")], ["Som (parte 1)", "Som (parte 2)"])

    def test_a_word_of_the_command_names_no_release_and_stays_a_word(self):
        self.write({"F1": TODO})
        for name in ("New", "yes", "YES", "a", "C", "p9"):
            with self.subTest(name):
                with self.assertRaisesRegex(AssertionError, "precisa de um nome"):
                    self.propose({"F1": ["a"]}, release=name)
        self.write({"F1": TODO, "F2": TODO}, [("P1", "Um", "F2", "New")], [("New", "P1")])
        for typed in ("new", "New"):
            self.assertEqual([c["id"] for c in json.loads(self.flow("--pack", typed))["candidates"]], ["F1"], "a release somebody called so by hand hides no command")

    def test_subagents_typed_with_packs_that_wait_does_not_say_that_all_goes_together(self):
        rest, everything = "só o que já está livre; o resto fica para outro `/pack`", "tudo já está livre, vai junto"
        self.write({"F1": TODO, "F2": TODO, "F3": ("todo", "F1"), "F4": ("todo", "F2"), "F5": ("todo", "F3, F4")})
        files = {"F1": ["a"], "F2": ["b"], "F3": {"files": ["c"], "opens_agents": True}, "F4": ["d"], "F5": ["e"]}
        for flags in ((), ("--flags", "subagents")):
            out = self.propose(files, flags=flags)
            self.assertEqual((rest in out, everything in out), (True, False), flags)
        self.write({"F1": TODO, "F2": TODO})
        self.assertIn(everything, self.propose({"F1": ["a"], "F2": ["b"]}, flags=("--flags", "subagents")))

    def test_a_dash_in_its_release_is_none_and_the_release_being_cut_is_its_own(self):
        for cell, more, release in (("—", {}, "Barco"), ("Barco", {"releases": [("Barco", "—")]}, None), ("Barco", {}, "Barco")):
            with self.subTest(cell=cell, release=release):
                self.write({"F1": TODO, "F2": TODO}, packs=[("P4", "Som bom", "F1, F2", cell)], **more)
                self.accept({"F1": ["a"], "F2": ["a"]}, release=release)
                self.assertEqual(self.packs(), {"P4": {"name": "Som bom", "features": ["F1", "F2"], "release": "Barco"}})
        self.write({"F1": TODO}, packs=[("P4", "Som bom", "F1", "Lancha")])
        self.accept({"F1": ["a"]})
        self.assertEqual(self.packs()["P5"]["name"], "Pack de F1 (de P4 Som bom)", "one of another release is not")

    def test_a_release_that_has_its_packs_is_never_cut_again_and_its_features_are_of_no_other_cut(self):
        self.write({"F1": TODO, "F2": ("todo", "F1"), "F3": TODO}, packs=[("P1", "Um", "F1", "Barco")], releases=[("Barco", "P1")])
        said = {c["id"]: c["held"] for c in json.loads(self.flow("--pack", "new"))["candidates"]}
        self.assertEqual(said, {"F2": "espera F1", "F3": None})
        blocks = json.loads(self.flow("--pack", "-", sent={"F3": {"files": ["a"]}}))["blocks"]
        told = [{**b, **dict.fromkeys(("icon", "name", "what", "first", "end", "test"), "x")} for b in blocks]
        for name in ("Barco", "barco", "BARCÔ"):
            self.assertIn("já tem os packs dele", self.flow("--pack", "-", sent={"F3": {"files": ["a"]}, "blocks": told, "release": name}, ok=False))
        for name in ("", "0.3.0 Barco", "P9", "Depois da 1.0"):
            self.assertIn("precisa de um nome", self.flow("--pack", "-", sent={"F3": {"files": ["a"]}, "blocks": told, "release": name}, ok=False))
        self.flow("--pack", "-", sent={"F3": {"files": ["a"]}, "blocks": told, "release": "Lancha"})
        self.flow("--pack", "yes")
        self.assertRegex(self.road.read_text(encoding="utf-8"), r"\| Barco \| P1 \|.*\n\| Lancha \| P2 \|", "after the ones already open")

    def test_a_release_written_with_no_pack_yet_is_the_one_the_cut_fills(self):
        self.write({"F1": TODO}, releases=[("Barco", "—")])
        self.accept({"F1": ["a"]}, release=None)
        self.assertIn("| Barco | P1 | planned · x |", self.road.read_text(encoding="utf-8"), "what the author wrote of it stays")

    def test_a_release_cut_by_hand_before_this_runs_with_no_migration(self):
        self.write({"F1": TODO, "F2": ("todo", "F1"), "F3": TODO}, packs=[("P8", "Dois", "F2", "Barco"), ("P3", "Um", "F1", "Barco"), ("P5", "Fora", "F3", "")],
                   releases=[("Barco", "P8, P3")])
        before = self.road.read_bytes()
        said = json.loads(self.flow("--pack", "p3"))
        self.assertEqual((said["packs"], said["run"], said["split"]), (["P3 Um"], "/feature F1 --delegate", None))
        self.assertIn("F2: espera F1. Rode `/pack P3` antes", self.flow("--pack", "P8", ok=False))
        self.assertEqual(json.loads(self.flow("--pack", "[P8, P3]"))["run"], "/feature [F1, F2] --delegate")
        self.assertEqual(json.loads(self.flow("--pack", "P5"))["run"], "/feature F3 --delegate", "and so does a pack of no release")
        self.assertEqual(self.road.read_bytes(), before)


class OnePackByIdTest(Written):
    OLD = {"at": "2026-12-29", "packs": [{"n": 3, "icon": "🎵", "name": "Som novo", "ids": ["F1"], "after": [], "alone": False, "marks": {}, "files": {}}]}

    def old(self, kept):
        (self.dir / ".claude/flow-packs").mkdir(exist_ok=True)
        (self.dir / ".claude/flow-packs/last.json").write_text(json.dumps(kept), encoding="utf-8")

    def test_a_number_of_a_proposal_of_before_never_runs_another_pack_in_silence(self):
        self.write({"F1": TODO, "F2": TODO}, packs=[("P3", "Conta", "F2", "")])
        self.old(self.OLD)
        self.assertIn('P3 era "Som novo" na última proposta, e no plano é "Conta": nada roda', self.flow("--pack", "P3", ok=False))
        self.write({"F1": TODO, "F2": TODO}, packs=[("P4", "Conta", "F2", "")])
        self.assertIn('P3 era "Som novo" na última proposta, e agora não é um pack do plano', self.flow("--pack", "P3", ok=False))
        self.assertEqual(json.loads(self.flow("--pack", "P4"))["packs"], ["P4 Conta"])

    def test_the_same_features_by_the_same_id_run(self):
        self.write({"F1": TODO}, packs=[("P3", "Conta", "F1", "")])
        self.old(self.OLD)
        self.assertEqual(json.loads(self.flow("--pack", "P3"))["packs"], ["P3 Conta"])

    def test_a_pack_of_the_plan_partly_built_runs_while_a_proposal_that_keeps_it_waits(self):
        for name in ("Som bom", 'Som bom ([D] "assim")', "Um nome comprido demais para caber numa linha da tela"):
            with self.subTest(name):
                self.write({"F1": TODO, "F2": ("dev", "")}, packs=[("P4", name, "F2, F1", "")])
                self.assertIn("**P4 🎵 ", self.propose({"F1": ["a"]}))
                self.assertEqual(json.loads(self.flow("--pack", "P4"))["run"], "/feature F1 --delegate")

    def test_an_id_the_plan_gave_to_another_pack_since_the_proposal_is_refused_and_so_is_the_yes(self):
        self.write({"F1": TODO, "F2": TODO})
        self.propose({"F1": ["a"], "F2": ["a"]})
        text = self.road.read_text(encoding="utf-8").replace("|---|---|---|---|\n", "|---|---|---|---|\n| P1 | Conta | F2 | |\n")
        self.road.write_text(text, encoding="utf-8")
        self.assertIn('no plano é "Conta"', self.flow("--pack", "P1", ok=False))
        self.assertIn("o plano mudou desde a proposta, em P1", self.flow("--pack", "yes", ok=False))
        self.assertEqual(self.road.read_text(encoding="utf-8"), text)

    def test_two_rows_with_one_id_run_neither(self):
        self.write({"F1": TODO, "F2": TODO}, packs=[("P3", "Conta", "F1", ""), ("P3", "Som", "F2", "")])
        self.assertIn("duas linhas para P3", self.flow("--pack", "P3", ok=False))

    def test_two_rows_with_one_id_are_neither_kept_by_the_cut_and_the_other_stays_as_it_was(self):
        for state, held in ((("dev", ""), {}), (TODO, {"F1": {"hold": "qual?"}})):
            with self.subTest(state):
                self.write({"F1": state, "F2": TODO}, packs=[("P3", "Conta", "F1", ""), ("P3", "Som", "F2", "")])
                self.accept({"F2": ["a"], **held})
                text = self.road.read_text(encoding="utf-8")
                self.assertIn("| P3 | Conta | F1 |  |", text)
                self.assertIn("| P4 | Pack de F2 (de P3 Som) | F2 | Barco |", text)
                self.assertNotIn("| P3 | Som", text)

    def test_a_proposal_nobody_can_read_is_none(self):
        self.write({"F1": TODO}, packs=[("P1", "Conta", "F1", "")])
        for kept in ({"packs": [3]}, {"blocks": 3, "release": "x"}, {"blocks": [{"id": 3}], "release": "x"}, [], 3, {"release": "Barco", "blocks": []}, self.OLD):
            with self.subTest(kept):
                self.old(kept)
                self.assertIn("nenhuma proposta espera", self.flow("--pack", "yes", ok=False))
                self.assertIn("P1 Conta", self.flow("--pack", "P1"))

    def test_two_that_cannot_go_together_send_to_the_one_that_is_free(self):
        self.write({"F1": TODO, "F2": TODO})
        self.accept({"F1": ["a"], "F2": ["b"]})
        self.check.write_text(self.check.read_text(encoding="utf-8").replace("| nome F1 |  |", "| nome F1 | F2 |"), encoding="utf-8")
        said = self.flow("--pack", "P1,P2", ok=False)
        self.assertIn("P1 🎵 Pack de F1 vem depois de P2 🎵 Pack de F2", said)
        self.assertIn("Rode `/pack P2` antes", said)
        self.assertTrue(json.loads(self.flow("--pack", "P2"))["run"])

    def test_the_letter_of_a_pipeline_all_built_says_so(self):
        self.write({"F1": TODO})
        self.accept({"F1": ["a"]})
        self.assertIn("comece por `/pack P1`", self.flow("--pack", "A", ok=False))
        self.set_state("F1", "dev")
        self.assertIn("tudo desse pipeline já foi construído", self.flow("--pack", "A", ok=False))

    def test_the_letter_is_of_the_release_on_the_table(self):
        self.write({"F1": TODO})
        self.accept({"F1": ["a"]})
        self.set_state("F1", "dev")
        self.road.write_text(self.road.read_text(encoding="utf-8").rstrip("\n") + "\n| F2 | o item F2 |  |\n", encoding="utf-8")
        self.check.write_text(self.check.read_text(encoding="utf-8") + "| F2 | nome F2 |  | todo |  |\n", encoding="utf-8")
        self.accept({"F2": ["b"]}, release="Lancha")
        self.assertIn("👉 `/pack P2`", self.flow("--pack"))
        self.assertIn("comece por `/pack P2`", self.flow("--pack", "A", ok=False))

    def test_a_feature_that_left_the_plan_is_said_and_never_a_traceback(self):
        """F230: a pack that waited for one whose feature was gone stopped in a KeyError."""
        self.write({"F1": TODO, "F2": ("todo", "F9")}, packs=[("P1", "Um", "F9, F1", "Barco"), ("P2", "Dois", "F2", "Barco")], releases=[("Barco", "P1, P2")])
        self.assertIn("F9", self.flow("--pack", "P1", ok=False))
        self.assertEqual(json.loads(self.flow("--pack", "P2"))["run"], "/feature F2 --delegate")
        self.write({"F1": TODO, "F2": TODO})
        self.propose({"F1": ["a"], "F2": ["b"]})
        self.road.write_text(self.road.read_text(encoding="utf-8").replace("| F2 | o item F2 |  |\n", ""), encoding="utf-8")
        self.assertIn("saíram do plano: F2", self.flow("--pack", "yes", ok=False))


class RoadmapTest(Written):
    """The page of the author: only the rows of the cut change."""

    def test_a_page_with_windows_ends_of_line_keeps_them(self):
        self.write({"F1": TODO}, feed="\r\n")
        self.accept({"F1": ["a"]})
        raw = self.road.read_bytes()
        self.assertEqual(raw.count(b"\n"), raw.count(b"\r\n"))
        self.assertIn("P1", self.packs())

    def test_a_roadmap_with_only_the_backlog_gets_the_tables_it_lacks(self):
        self.write({"F1": TODO})
        for end in ("", "\n", "\n\n\n"):
            with self.subTest(repr(end)):
                self.road.write_text("# Plano\n\n| Id | Item | Release |\n|---|---|---|\n| F1 | o item F1 | |" + end, encoding="utf-8")
                self.accept({"F1": ["a"]})
                self.assertEqual(self.packs()["P1"]["features"], ["F1"])
                self.assertIn("## Releases\n\n| Release | Packs | O que o autor vê |\n|---|---|---|\n| Barco | P1 |", self.road.read_text(encoding="utf-8"))
                self.assertEqual(json.loads(self.flow("--pack", "P1"))["packs"], ["P1 🎵 Pack de F1"])

    def add_table(self, before, *lines):
        self.road.write_text(self.road.read_text(encoding="utf-8").replace(before, "## Abertos\n\n" + "\n".join(lines) + f"\n\n{before}"), encoding="utf-8")

    def test_a_row_in_a_second_table_is_written_where_it_is(self):
        done = {"F1": TODO, "F2": ("done", "")}, [("P1", "Um", "F2", "0.1.0 Velho")], [("0.1.0 Velho", "P1")]
        self.write(*done)
        self.add_table("## Packs", "| Release | Packs | O que o autor vê |", "|---|---|---|", "| Barco | — | planned · x |")
        self.accept({"F1": ["a"]}, release=None)
        self.assertEqual([line for line in self.road.read_text(encoding="utf-8").splitlines() if line.startswith("| Barco |")], ["| Barco | P2 | planned · x |"])
        self.write(*done)
        self.add_table("## Backlog", "| Id | Pack | Features | Release |", "|---|---|---|---|", "| P2 | Dois | F1 | |")
        self.accept({"F1": ["a"]})
        self.assertEqual(self.packs()["P2"], {"name": "Dois", "features": ["F1"], "release": "Barco"})

    def test_what_would_not_read_back_is_not_written(self):
        """A table of stories with a column less, and a release already written in two rows."""
        for before, lines, more in (("## Backlog", ("| Pack | No fim |", "|---|---|"), {}),
                                    ("## Packs", ("| Release | Packs |", "|---|---|", "| Barco | — |"), {"releases": [("Barco", "—")]})):
            with self.subTest(before):
                self.write({"F1": TODO}, **more)
                self.add_table(before, *lines)
                text = self.road.read_bytes()
                self.propose({"F1": ["a"]})
                self.assertIn("nada foi escrito", self.flow("--pack", "yes", ok=False))
                self.assertEqual(self.road.read_bytes(), text)

    def test_whatever_the_plan_the_yes_leaves_each_feature_in_one_pack_and_every_item_as_it_was(self):
        rnd = random.Random(231)
        for round_ in range(150):
            ids = [f"F{n}" for n in range(1, rnd.randint(2, 10))]
            state = {i: (rnd.choice(("todo", "todo", "dev", "doing")), "") for i in ids}
            packs, left = [], ids[:]
            while left and rnd.random() < .8:
                mine = [left.pop(0) for _ in range(min(len(left), rnd.randint(1, 3)))]
                packs.append((f"P{len(packs) * 2 + 1}", f"pack {len(packs)}", ", ".join(mine), "0.1.0 Velho" if rnd.random() < .2 else ""))
            closed = [k for k, _, _, r in packs if r]
            self.write(state, packs, [("0.1.0 Velho", ", ".join(closed))] if closed else [])
            now = Plan.load(Project(self.dir, self.dir / ".claude/flow.json"))
            free = [i for i in ids if state[i][0] == "todo"]
            if not free:
                continue
            rnd.shuffle(free)
            blocks = [{"n": n, "ids": free[at:at + 2], "after": [], "alone": False} for n, at in enumerate(range(0, len(free), 2), 1)]
            blocks = [{"name": f"novo {b['n']}", "icon": "i", "what": "w", "first": "f", "end": "e", "test": "t", **b} for b in cut.numbered(now, blocks)]
            cut.accept(now.project, now, {"release": "Barco", "sees": "s", "blocks": blocks})
            after = Plan.load(now.project)
            held = [f for v in after["all_packs"].values() for f in v["features"]]
            self.assertEqual(len(held), len(set(held)), round_)
            self.assertEqual({f for v in now["all_packs"].values() for f in v["features"]} | set(free), set(held))
            self.assertEqual((after["titles"], after["state"], after["deps"]), (now["titles"], now["state"], now["deps"]))
            self.assertEqual([k for r in after["releases"] if r["name"] == "Barco" for k, _ in r["packs"]], [b["id"] for b in blocks])
            words = self.road.read_text(encoding="utf-8")
            self.assertTrue(all(name in words for _, name, _, _ in packs), "the name of a pack that left stays in the one that took it")
            self.assertEqual(after.twice, [])


if __name__ == "__main__":
    unittest.main()
