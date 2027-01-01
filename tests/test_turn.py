"""skills/flow/scripts/turn/turn.py (F142): the block the report of a batch opens with."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills" / "flow" / "scripts"))
from sources import lang  # noqa: E402
from turn.turn import turn_block  # noqa: E402

CLEAN = {"module_cycles": 0, "propagation_cost": 0.05, "complexity_excess_over_10": 100}
LINE = {"kind": "feature", "project": "🧺 Feira", "version": "0.2.0", "ids": ["F2"], "files": 3, "insertions": 40, "deletions": 5, "tests": "12/0/1",
        "mode": "auto", "effort": "medium", "cost": {"energy": 300_000, "active_minutes": 4}, "canon": CLEAN,
        "hostile": {"bugs": 1, "old": 2}}


def built(i, energy=300_000, **more):
    return {**LINE, "version": f"0.1.{i}", "ids": [f"F1{i}"], "cost": {"energy": energy, "active_minutes": 1}, **more}


class TurnTest(unittest.TestCase):
    def setUp(self):
        lang.use("pt")  # these tests read the Portuguese of Flow (T80)

    def rows(self, line, before=(), names=None, why=None):
        self.block = turn_block(line, list(before), names or {}, why)
        cells = [[c.strip() for c in r.strip("|").split("|")] for r in self.block[2:]]
        self.assertTrue(all(len(c) == 4 for c in cells), self.block)
        self.assertEqual([c[1] for c in cells], ["Pedido", "Mudança", "Energia", "Revisão", "Testes", "Projeto", "Satisfação"])
        return {c[1]: (c[2], c[3]) for c in cells}

    def test_every_batch_opens_with_the_same_seven_rows(self):
        rows = self.rows(LINE, [built(i) for i in range(3)], {"F2": "riscar o que comprei"})
        self.assertEqual(self.block[0], "| | | 🧺 Feira · v0.1.2 → v0.2.0 | |")
        self.assertEqual(rows, {
            "Pedido": ("**F2** riscar o que comprei", ""), "Mudança": ("🟩 +40 🟥 −5 · 📄 3", ""),
            "Energia": ("300k · 4 min", "🟢 na média"), "Revisão": ("🔧 1/3 bugs", "🟡"),
            "Testes": ("12 ✅ · 0 ❌ · 1 ⏭️", "🟢"), "Projeto": ("95% → 95%", "🟢 ="),
            "Satisfação": ("Sₜ sua vez", "S̄ ⚪ sem teste")})

    def test_who_never_programmed_gets_it_with_no_canon_and_no_satisfaction_number(self):
        """F255: `explain: result`."""
        lang.use("pt", result=True)
        before = [built(1), {"kind": "notes", "version": "0.1.1", "fates": {"approved": 2}, "satisfaction": 1.0}]
        said = turn_block(LINE, before, {"F2": "riscar o que comprei"}, result=True)
        self.assertEqual(len(said), len(turn_block(LINE, before, {})) - 1)
        self.assertEqual(said[-1], "| 🏄 | Satisfação | sua vez |  |")
        self.assertNotIn("🔬", "".join(said))

    def test_the_block_opens_with_the_project_that_moved(self):
        """"o ícone do flow parece que foi o flow que subiu" (F194)."""
        title = lambda **m: self.rows({**LINE, **m}, [built(1)]) and self.block[0]
        self.assertEqual(title(project="🌊 Flow"), "| | | 🌊 Flow · v0.1.1 → v0.2.0 | |")
        self.assertEqual(title(version="0.1.1"), "| | | 🧺 Feira · v0.1.1 | |", "a batch that moved no version says one")
        self.assertEqual(title(project="Pão | Vinho\n"), "| | | Pão / Vinho · v0.1.1 → v0.2.0 | |", "the table holds")

    def test_a_row_with_nothing_to_say_says_why_and_stays(self):
        bare = {"kind": "feature", "version": "0.1.0", "ids": [], "files": 0, "insertions": 0, "deletions": 0, "tests": ""}
        rows = self.rows(bare, why="no python | here\nat all")
        self.assertEqual(self.block[0], "| | | v0.1.0 | |", "a line with no project says the version alone")
        self.assertEqual(rows["Energia"], ("não medida", "⚪"))
        self.assertEqual(rows["Revisão"], ("não rodou", "⚪"))
        self.assertEqual(rows["Testes"], ("não informados", "⚪"))
        self.assertEqual(rows["Projeto"], ("não medido: no python / here at all", "⚪"))
        self.assertNotIn("0k", "\n".join(self.block), "what was not measured is never a zero")

    def test_the_energy_is_read_against_the_usual_of_the_project(self):
        usual = [built(i) for i in range(3)]
        light = lambda energy, before=usual, **m: self.rows({**LINE, "cost": {"energy": energy, "active_minutes": 1}, **m}, before)["Energia"]
        self.assertEqual(light(150_000)[1], "🟢 **−50%**")
        self.assertEqual(light(600_000)[1], "🟡 **+100%**")
        self.assertEqual(light(630_000)[1], "🔴 **+110%**")
        self.assertEqual(light(600_000, ids=["F2", "F3"]), ("600k (300k cada) · 1 min", "🟢 na média"))
        self.assertEqual(light(600_000, usual[:2])[1], "⚪ sem média")
        high = [built(i + 5, 900_000, effort="high") for i in range(3)]
        self.assertEqual(light(900_000, usual + high, effort="high")[1], "🟢 na média", "high is read against high")

    def test_a_feature_that_comes_back_is_read_by_all_it_cost(self):
        usual = [built(i) for i in range(3)]
        merge = {**LINE, "cost": {"energy": 30_000, "active_minutes": 1}}
        self.assertEqual(self.rows(merge, usual + [built(9, 900_000, ids=["F2"])])["Energia"],
                         ("30k · 1 min", "🔴 **+210%** · soma 930k"))
        self.assertEqual(self.rows(merge, usual + [built(9, 370_000, ids=["F2", "F3"])])["Energia"][1],
                         "🟢 **−33%** · soma 400k", "two features share what they cost together")

    def test_the_canon_of_a_batch_is_read_against_the_batch_before(self):
        worse = {**CLEAN, "complexity_excess_over_10": 103}
        release = {"kind": "canon", "summary": {**CLEAN, "complexity_excess_over_10": 50}}
        self.assertEqual(self.rows({**LINE, "canon": worse}, [release, built(1)])["Projeto"][1],
                         "🟡 excesso de complexidade 100 → 103")
        fell = {**CLEAN, "complexity_excess_over_10": 250, "propagation_cost": 0.2}
        self.assertEqual(self.rows({**LINE, "canon": fell}, [built(1)])["Projeto"][1], "🔴 propagação 5% → 20%")
        self.assertEqual(self.rows({**LINE, "canon": CLEAN}, [built(1, canon=fell)])["Projeto"][1], "🟢 propagação 20% → 5%")
        self.assertEqual(self.rows(LINE)["Projeto"], ("95%", "⚪ primeira medida"))

    def test_a_red_suite_and_a_review_that_found_nothing_have_their_light(self):
        rows = self.rows({**LINE, "tests": "10/2/0", "hostile": {"bugs": 0}})
        self.assertEqual((rows["Testes"], rows["Revisão"]), (("10 ✅ · 2 ❌ · 0 ⏭️", "🔴"), ("0 bugs", "🟢")))

    def test_the_last_satisfaction_stands_beside_the_turn_of_the_author(self):
        notes = {"kind": "notes", "approve": 1, "demand": 1, "kinds": {"correção": 1}}
        self.assertEqual(self.rows(LINE, [notes])["Satisfação"], ("Sₜ sua vez", "S̄ 😐 0.50"))

    def test_the_satisfaction_of_the_block_is_the_one_of_the_last_three_tests(self):
        test = lambda good, bad: {"kind": "notes", "approve": good, "demand": bad, "kinds": {"correção": bad} if bad else {}}
        self.assertEqual(self.rows(LINE, [test(0, 9), test(1, 0), test(1, 0), test(0, 0), test(0, 2)])["Satisfação"][1], "S̄ 😐 0.50",
                         "the one with only questions takes no place (F203)")
        self.assertEqual(self.rows(LINE, [test(0, 0)])["Satisfação"][1], "S̄ ⚪ sem nota")

    def test_a_request_is_a_title_cut_at_a_word(self):
        long = "the report of a batch opens with one block, from version to version"
        self.assertEqual(self.rows(LINE, names={"F2": long})["Pedido"][0], "**F2** the report of a batch opens with one…")
        self.assertEqual(self.rows({**LINE, "ids": ["F2", "F3"]}, names={"F2": "a lista", "F3": "o preço"})["Pedido"][0],
                         "**F2** a lista · **F3** o preço")
        self.assertEqual(self.rows({**LINE, "ids": ["F2", "F3", "F4", "F5"]}, names={"F2": "a lista"})["Pedido"][0],
                         "**F2**, **F3**, **F4**, **F5**")

    def test_the_review_says_what_was_fixed_of_what_was_found_and_what_entered(self):
        review = lambda **h: self.rows({**LINE, "hostile": h})["Revisão"]
        self.assertEqual(review(bugs=2, old=0, items=1), ("🔧 2/2 bugs · 🆕 1 item", "🟢"))
        self.assertEqual(review(bugs=1, old=3, known=1, items=2), ("🔧 1/5 bugs · 🆕 2 itens", "🟡"))
        self.assertEqual(review(bugs=0, items=1), ("0 bugs · 🆕 1 item", "🟢"), "a hypothesis alone enters too")

    def test_a_model_with_no_weight_of_its_own_is_named(self):
        tokens = {"in": 1000, "w5": 0, "w1h": 0, "read": 0, "out": 0}
        cost = lambda model: {"energy": 1000, "active_minutes": 1, "main": {model: tokens}, "agents": {}}
        self.assertEqual(self.rows({**LINE, "cost": cost("claude-opus-9-1")})["Energia"][0], "1k · 1 min · ⚠️ sem peso: claude-opus-9-1")
        self.assertEqual(self.rows({**LINE, "cost": cost("claude-haiku-4-5-20251001")})["Energia"][0], "1k · 1 min")

    def test_a_million_has_two_decimals(self):
        self.assertEqual(self.rows({**LINE, "cost": {"energy": 1_060_000, "active_minutes": 11}})["Energia"][0], "1.06M · 11 min")

    def test_a_score_that_rose_still_names_the_measure_that_got_worse(self):
        was, now = {**CLEAN, "propagation_cost": 0.3}, {**CLEAN, "complexity_excess_over_10": 110}
        self.assertEqual(self.rows({**LINE, "canon": now}, [built(1, canon=was)])["Projeto"][1],
                         "🟡 excesso de complexidade 100 → 110")

    def test_a_new_cycle_counts_once(self):
        now = {**CLEAN, "module_cycles": 1, "modules_in_cycles": 2}
        self.assertEqual(self.rows({**LINE, "canon": now}, [built(1, canon={**CLEAN, "modules_in_cycles": 0})])["Projeto"][1],
                         "🔴 ciclos 0 → 1")


if __name__ == "__main__":
    unittest.main()
