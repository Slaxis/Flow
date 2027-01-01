"""F259: what only the author can finish says in the plan what it waits for, with a ✋ in the cell of dependencies. It is not done by the approval of a test
nor by the close of its release, nobody builds it, it holds no release, and the author reads it in one line until they say it happened."""
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_packs_of_the_release as packs_of  # noqa: E402

HAND = "✋ publicar o jogo num site, com uma conta sua"
SAID = "publicar o jogo num site, com uma conta sua"


class OnlyTheAuthor(packs_of.Written):
    def plan(self, f1="dev", f2=("todo", f"F1, {HAND}"), f3=("todo", ""), mode="auto", releases=(("Casa", "P1"),), packs=None, explain="short", **cfg_more):
        self.write({"F1": (f1, ""), "F2": f2, "F3": f3},
                   packs or [("P1", "Publicar", "F1, F2", "Casa"), ("P2", "Som", "F3", "")], list(releases), mode)
        self.check.write_text(self.check.read_text(encoding="utf-8").replace("nome F2", "o jogo na internet"), encoding="utf-8")
        (self.dir / "VERSION").write_text("0.1.0\n", encoding="utf-8")
        cfg = self.dir / ".claude" / "flow.json"
        cfg.write_text(json.dumps({**json.loads(cfg.read_text(encoding="utf-8")), "explain": explain, **cfg_more}), encoding="utf-8")

    def step(self):
        return json.loads(self.flow("--auto"))

    def state(self, i="F2"):
        return json.loads(self.flow("--json"))["state"][i]

    def test_the_approval_of_the_test_and_the_close_of_its_release_do_not_finish_it(self):
        self.plan(f2=("done", f"F1, {HAND}"))
        self.assertEqual(self.state(), "todo", "a state written with no word of the author")
        road = self.road.read_text(encoding="utf-8")
        self.road.write_text(road.replace("| Casa | P1 |", "| 0.1.0 Casa | P1 |").replace("| F2 | o item F2 |  |", "| F2 | o item F2 | 0.1.0 |"), encoding="utf-8")
        self.assertIn("| F2 | o item F2 | 0.1.0 |", self.road.read_text(encoding="utf-8"), "the setup")
        self.assertEqual(self.state(), "todo", "closed with its release")
        self.assertIn(f"✋ Com você, quando puder: {SAID} (F2)", self.flow())

    def test_their_word_takes_the_mark_out_and_it_is_done(self):
        self.plan(f2=("done", "F1"))
        self.assertEqual(self.state(), "done")
        self.assertNotIn("✋", self.flow())

    def test_it_holds_no_release_and_the_stop_says_it_in_one_line(self):
        for mode in ("auto", "semi", "manual"):
            with self.subTest(mode):
                self.plan(f3=("dev", ""), mode=mode)
                step = self.step()
                self.assertEqual((step["kind"], step["stop"]), ("test", True))
                self.assertEqual(step["yours"], f"✋ Com você, quando puder: {SAID} (F2)")
                self.flow("--notes", "0.1.0", "--fates", "aprovou=1")
                self.assertIn("/release --close", self.flow("--next"))
                (self.dir / ".claude/flow-ledger.jsonl").unlink()

    def test_it_is_never_offered_to_build(self):
        for mode in ("auto", "semi", "manual"):
            with self.subTest(mode):
                self.plan(f1="todo", mode=mode)
                self.assertNotIn("F2", self.flow("--next"))
                self.assertNotIn("✋", self.flow(), "what it needs is not built, so there is nothing to do yet")
                self.assertEqual(json.loads(self.flow("--pack", "P1"))["run"], "/feature F1 --delegate")
        self.plan(f1="todo", releases=(), packs=[("P1", "Publicar", "F1, F2", "")])
        self.assertNotIn("F2", [c["id"] for c in json.loads(self.flow("--pack", "new"))["candidates"]])

    def test_it_is_not_in_the_stretch_of_the_pointer_nor_missed_from_the_track(self):
        self.plan(f1="todo", releases=())
        self.road.write_text(self.road.read_text(encoding="utf-8") + "\n## Trilha\n\n| Ponteiro | Trilha |\n|---|---|\n| F3 | F1, F3 |\n", encoding="utf-8")
        self.assertEqual(self.step()["ids"], ["F1", "F3"])
        self.assertNotIn("fora da trilha", self.flow())

    def test_with_nothing_else_to_build_the_step_is_theirs(self):
        self.plan(f1="done", f3=("done", ""), releases=())
        step = self.step()
        self.assertEqual((step["run"], step["stop"], step["kind"]), (None, True, "yours"))
        self.assertIn(f"{SAID} (F2)", step["why"])
        self.assertNotIn("yours", step, "said once")
        self.plan(f1="done", f3=("done", ""), releases=(), mode="manual")
        self.assertIn(f"o que vem agora é seu: {SAID} (F2)", self.flow("--next"))

    def test_who_never_programmed_reads_no_id_in_it(self):
        self.plan(f3=("dev", ""), explain="result")
        self.assertEqual(self.step()["yours"], f"✋ Com você, quando puder: {SAID}")

    def test_what_needs_it_waits_for_it(self):
        """F3 stands on what the author publishes: it is not built before, and its release is not composed over it."""
        self.plan(f3=("todo", "F2"), releases=(("Casa", "P1, P2"),), packs=[("P1", "Publicar", "F1, F2", "Casa"), ("P2", "Som", "F3", "Casa")])
        for mode in ("auto", "manual"):
            self.set_cfg_mode(mode)
            self.assertIn(SAID, self.flow("--next"))
            self.assertNotIn("/feature", self.flow("--next"))
        self.assertEqual(self.step()["kind"], "yours")
        self.assertIn("| ⏳ esperando | Som (P2) | nome F3 | 0/1 | ✋ o jogo na internet (F2) |", self.flow("--pack"), "the table says what it waits for")

    def set_cfg_mode(self, mode):
        cfg = self.dir / ".claude" / "flow.json"
        cfg.write_text(json.dumps({**json.loads(cfg.read_text(encoding="utf-8")), "mode": mode}), encoding="utf-8")

    def test_the_table_of_the_release_shows_it_with_the_author_and_not_done(self):
        self.plan(f2=("todo", HAND), releases=(("Casa", "P1, P2"),), packs=[("P1", "Publicar", "F2", "Casa"), ("P2", "Som", "F1, F3", "Casa")])
        table = self.flow("--pack")
        self.assertIn(f"| ✋ com você | Publicar (P1) | o jogo na internet | 0/0 | {SAID} |", table)
        self.assertIn("0 de 2 packs", table)

    def test_a_pack_held_by_the_part_of_the_author_in_it_does_not_wait_for_itself(self):
        self.plan(f1="dev", f2=("todo", HAND), f3=("todo", "F2"), packs=[("P1", "Publicar", "F1, F2, F3", "Casa")])
        row = next(line for line in self.flow("--pack").splitlines() if "(P1) |" in line)
        self.assertIn("| ✋ o jogo na internet (F2) |", row)
        self.assertNotIn("(P1)", row.split("|")[5])

    def test_a_pack_of_the_author_is_not_one_that_the_warning_of_a_large_release_counts(self):
        todo = ("todo", "")
        for f4, n in ((todo, 1), (("todo", HAND), 0)):
            with self.subTest(f4):
                self.write({"F1": todo, "F2": todo, "F3": todo, "F4": f4}, [(f"P{k}", f"Pack {k}", f"F{k}", "Casa") for k in range(1, 5)], [("Casa", "P1, P2, P3, P4")], "auto")
                self.assertEqual(sum(c["check"] == "release grande" for c in json.loads(self.flow("--prepare-auto"))), n)

    def test_with_its_request_to_another_project_open_it_is_not_said_to_be_ready(self):
        for state, said in (("", False), ("done", True)):
            with self.subTest(state):
                self.plan(f2=("todo", f"R1, {HAND}"))
                self.road.write_text(self.road.read_text(encoding="utf-8") + "\n## Pedidos\n\n| Id | Para | Pedido | Espera | Estado |\n|---|---|---|---|---|\n"
                                     f"| R1 | lib | assinar o pacote | F2 | {state} |\n", encoding="utf-8")
                self.assertEqual("✋ Com você" in self.flow(), said)

    def test_one_that_waits_for_the_hand_test_is_ready_when_what_it_needs_was_closed(self):
        for closed, said in (("", False), ("0.1.0", True)):
            with self.subTest(closed):
                self.plan(f2=("todo", f"F1, T1, {HAND}"), ids="FT", hand_proof=["T1"])
                self.check.write_text(self.check.read_text(encoding="utf-8") + "| T1 | o teste | | todo | |\n", encoding="utf-8")
                self.road.write_text(self.road.read_text(encoding="utf-8").replace("| F1 | o item F1 |  |", f"| F1 | o item F1 | {closed} |") + "| T1 | o teste | |\n", encoding="utf-8")
                self.assertEqual("✋ Com você" in self.flow(), said)

    def test_nothing_is_guessed_from_the_words_of_an_item(self):
        self.plan(f2=("todo", "F1"))
        self.road.write_text(self.road.read_text(encoding="utf-8").replace("| F2 | o item F2 |", "| F2 | ✋ publicar pede uma conta do autor |"), encoding="utf-8")
        self.assertEqual(self.step()["ids"], ["F2"])


if __name__ == "__main__":
    unittest.main()
