"""skills/flow/scripts/turn.py (F142): the block the report of a batch opens with."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills" / "flow" / "scripts"))
from turn import turn_block  # noqa: E402

CLEAN = {"module_cycles": 0, "propagation_cost": 0.05, "complexity_excess_over_10": 100}
LINE = {"kind": "feature", "version": "0.2.0", "ids": ["F2"], "files": 3, "insertions": 40, "deletions": 5, "tests": "12/0/1",
        "mode": "auto", "effort": "medium", "cost": {"energy": 300_000, "active_minutes": 4}, "canon": CLEAN,
        "hostile": {"bugs": 1, "old": 2}}


def built(i, energy=300_000, **more):
    return {**LINE, "version": f"0.1.{i}", "ids": [f"F1{i}"], "cost": {"energy": energy, "active_minutes": 1}, **more}


class TurnTest(unittest.TestCase):
    def rows(self, line, before=(), names=None, why=None):
        self.block = turn_block(line, list(before), names or {}, why)
        cells = [[c.strip() for c in r.strip("|").split("|")] for r in self.block[4:]]
        self.assertTrue(all(len(c) == 4 for c in cells), self.block)
        self.assertEqual([c[1] for c in cells], ["Pedido", "Mudança", "Energia", "Revisão", "Testes", "Projeto", "Satisfação"])
        return {c[1]: (c[2], c[3]) for c in cells}

    def test_every_batch_opens_with_the_same_seven_rows(self):
        rows = self.rows(LINE, [built(i) for i in range(3)], {"F2": "riscar o que comprei"})
        self.assertEqual(self.block[0], "### 🌊 v0.1.2 → v0.2.0")
        self.assertEqual(rows, {
            "Pedido": ("**F2** riscar o que comprei", ""), "Mudança": ("+40 −5 · 3 arquivos", ""),
            "Energia": ("300k · 4 min", "🟢 na média"), "Revisão": ("3 bugs · 🔧 1 corrigido · 📋 2 no plano", "🟡"),
            "Testes": ("12 passaram · 0 falharam · 1 pulados", "🟢"), "Projeto": ("95% → 95%", "🟢 igual"),
            "Satisfação": ("🫵 sua vez", "⚪ primeiro teste")})

    def test_a_row_with_nothing_to_say_says_why_and_stays(self):
        bare = {"kind": "feature", "version": "0.1.0", "ids": [], "files": 0, "insertions": 0, "deletions": 0, "tests": ""}
        rows = self.rows(bare, why="no python | here\nat all")
        self.assertEqual(self.block[0], "### 🌊 v0.1.0")
        self.assertEqual(rows["Energia"], ("não medida: não achei as sessões do agente", "⚪"))
        self.assertEqual(rows["Revisão"], ("não rodou", "⚪"))
        self.assertEqual(rows["Testes"], ("não informados", "⚪"))
        self.assertEqual(rows["Projeto"], ("não medido: no python / here at all", "⚪"))
        self.assertNotIn("0k", "\n".join(self.block), "what was not measured is never a zero")

    def test_the_energy_is_read_against_the_usual_of_the_project(self):
        usual = [built(i) for i in range(3)]
        light = lambda energy, before=usual, **m: self.rows({**LINE, "cost": {"energy": energy, "active_minutes": 1}, **m}, before)["Energia"]
        self.assertEqual(light(150_000)[1], "🟢 −50% da média")
        self.assertEqual(light(600_000)[1], "🟡 +100% da média")
        self.assertEqual(light(630_000)[1], "🔴 +110% da média")
        self.assertEqual(light(600_000, ids=["F2", "F3"]), ("600k · 300k por feature · 1 min", "🟢 na média"))
        self.assertEqual(light(600_000, usual[:2])[1], "⚪ ainda sem média")
        high = [built(i + 5, 900_000, effort="high") for i in range(3)]
        self.assertEqual(light(900_000, usual + high, effort="high")[1], "🟢 na média", "high is read against high")

    def test_a_feature_that_comes_back_is_read_by_all_it_cost(self):
        usual = [built(i) for i in range(3)]
        merge = {**LINE, "cost": {"energy": 30_000, "active_minutes": 1}}
        self.assertEqual(self.rows(merge, usual + [built(9, 900_000, ids=["F2"])])["Energia"],
                         ("30k · 1 min", "🔴 +210% da média · já soma 930k"))
        self.assertEqual(self.rows(merge, usual + [built(9, 370_000, ids=["F2", "F3"])])["Energia"][1],
                         "🟢 −33% da média · já soma 400k", "two features share what they cost together")

    def test_the_canon_of_a_batch_is_read_against_the_batch_before(self):
        worse = {**CLEAN, "complexity_excess_over_10": 103}
        release = {"kind": "canon", "summary": {**CLEAN, "complexity_excess_over_10": 50}}
        self.assertEqual(self.rows({**LINE, "canon": worse}, [release, built(1)])["Projeto"][1],
                         "🟡 piorou: excesso de complexidade 100 → 103")
        fell = {**CLEAN, "complexity_excess_over_10": 250, "propagation_cost": 0.2}
        self.assertEqual(self.rows({**LINE, "canon": fell}, [built(1)])["Projeto"][1], "🔴 piorou: propagação 5% → 20% (+1)")
        self.assertEqual(self.rows({**LINE, "canon": CLEAN}, [built(1, canon=fell)])["Projeto"][1], "🟢 melhorou")
        self.assertEqual(self.rows(LINE)["Projeto"], ("95%", "⚪ primeira medida"))

    def test_a_red_suite_and_a_review_that_found_nothing_have_their_light(self):
        rows = self.rows({**LINE, "tests": "10/2/0", "hostile": {"bugs": 0}})
        self.assertEqual((rows["Testes"], rows["Revisão"]), (("10 passaram · 2 falharam", "🔴"), ("nenhum bug", "🟢")))

    def test_the_last_satisfaction_stands_beside_the_turn_of_the_author(self):
        notes = {"kind": "notes", "approve": 1, "demand": 1, "kinds": {"correção": 1}}
        self.assertEqual(self.rows(LINE, [notes])["Satisfação"], ("🫵 sua vez", "😐 0.50 no último"))


    def test_a_test_with_no_score_is_not_the_first_nor_hidden_by_an_older_one(self):
        scored = {"kind": "notes", "approve": 1, "demand": 0, "kinds": {}}
        self.assertEqual(self.rows(LINE, [scored, {"kind": "notes", "approve": 0, "demand": 0, "kinds": {}}])["Satisfação"][1],
                         "⚪ o último não teve nota")

    def test_a_score_that_rose_says_so_beside_the_measure_that_got_worse(self):
        was, now = {**CLEAN, "propagation_cost": 0.3}, {**CLEAN, "complexity_excess_over_10": 110}
        self.assertEqual(self.rows({**LINE, "canon": now}, [built(1, canon=was)])["Projeto"][1],
                         "🟡 melhorou, mas piorou: excesso de complexidade 100 → 110")

    def test_a_new_cycle_counts_once(self):
        now = {**CLEAN, "module_cycles": 1, "modules_in_cycles": 2}
        self.assertEqual(self.rows({**LINE, "canon": now}, [built(1, canon={**CLEAN, "modules_in_cycles": 0})])["Projeto"][1],
                         "🔴 piorou: ciclos 0 → 1")


if __name__ == "__main__":
    unittest.main()
