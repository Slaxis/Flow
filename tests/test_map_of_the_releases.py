"""F271: `/release` shows every open release, one line each, with the next one marked, and the id that each one keeps."""
import re
import unittest

import test_packs_of_the_release as base
from project.plan import Plan
from project.project import Project
from project.releases import named
from release.map import notices

TODO, DEV, DONE = base.TODO, ("dev", ""), ("done", "")


class Map(base.Written):
    def rows(self, text=None):
        """Release → (state, id, built)."""
        rows = [[c.strip(" *") for c in line.strip("|").split("|")] for line in (text or self.flow("--map")).splitlines() if line.startswith("| ")][1:]
        return {r[2]: (r[0], r[1], r[4]) for r in rows}

    def three(self, **states):
        self.write({"F1": TODO, "F2": TODO, "F3": TODO, "F4": TODO, **states}, [("P1", "um", "F1, F2", "Casa"), ("P2", "dois", "F3", "Barco")],
                   [("Casa", "P1"), ("Barco", "P2"), ("0.1.0 Velho", "—")])

    def plan(self):
        return Plan.load(Project(self.dir, self.dir / ".claude/flow.json"))


class TheMapTest(Map):
    def test_each_open_release_is_one_line_and_the_next_is_the_one_pack_opens(self):
        self.three()
        text = self.flow("--map")
        self.assertEqual(list(self.rows(text)), ["Casa", "Barco"])
        self.assertEqual([s for s, _, _ in self.rows(text).values()], ["▶️ próximo", "⏳ depois"])
        self.assertIn("### 📋 Casa", self.flow("--pack"))
        self.assertIn("- 1 feature a construir não está em release nenhum.", text)

    def test_nothing_left_to_build_says_test_or_close(self):
        self.three(F3=DEV)
        self.assertEqual(self.rows()["Barco"], ("🧪 testar", "—", "1/1"))
        self.three(F3=DONE)
        self.assertEqual(self.rows()["Barco"][0], "✅ fechar")

    def test_a_release_half_built_is_marked_and_two_of_them_are_said(self):
        self.three(F1=DEV)
        self.assertNotIn("pela metade", self.flow("--map"))
        self.write({"F1": DEV, "F2": TODO, "F3": ("doing", "")}, [("P1", "um", "F1, F2", "Casa"), ("P2", "dois", "F3", "Barco")], [("Casa", "P1"), ("Barco", "P2")])
        text = self.flow("--map")
        self.assertEqual([s for s, _, _ in self.rows(text).values()], ["▶️ próximo", "🔨 começado"])
        self.assertIn("- 2 releases estão pela metade", text)

    def test_a_release_with_no_pack_or_an_empty_one_waits_to_be_detailed(self):
        self.write({"F1": TODO}, [("P1", "um", "F1", "Casa"), ("P2", "dois", "", "Barco")], [("Casa", "P1"), ("Barco", "P2"), ("Ponte", "")])
        self.assertEqual([self.rows()[k][0] for k in ("Barco", "Ponte")], ["📝 a detalhar"] * 2)

    def test_a_pack_the_plan_lost_keeps_its_release_from_the_test_and_an_id_it_lost_hides_no_start(self):
        self.write({"F1": DEV, "F2": TODO, "F3": TODO}, [("P0", "zero", "F3", "Casa"), ("P1", "um", "F1", "Barco"), ("P2", "dois", "F1, F2, F9", "Ponte")],
                   [("Casa", "P0"), ("Barco", "P1, P8"), ("Ponte", "P2")])
        self.assertEqual([self.rows()[k][0] for k in ("Barco", "Ponte")], ["📝 a detalhar", "🔨 começado"])

    def test_what_is_built_and_no_pr_will_carry_is_still_underway(self):
        self.three(F3=("built", ""))
        self.assertEqual(self.rows()["Barco"][0], "🔨 começado")

    def test_no_open_release_is_said(self):
        self.write({"F1": TODO})
        self.assertIn("Nenhum release aberto", self.flow("--map"))

    def test_what_one_notices_goes_without_where_it_came_from(self):
        for said, left in (("planned · 2026-01-02 · um barco", "um barco"), ("harvested · 2026-01-02, composed again 2026-01-03 · um barco", "um barco"),
                           ("(0.3.0) um barco", "um barco"), ("v0.3.0: um barco", "um barco"), ('[D] 2026-01-02 "quero: isso", e "vai": um barco', "um barco"),
                           ("um barco · dois remos", "um barco · dois remos"), ("", "")):
            self.assertEqual(notices(said), left)
        long = notices("palavra " * 40)
        self.assertLessEqual(len(long), 101)
        self.assertTrue(long.endswith("palavra…"))
        self.assertEqual(notices("x " * 45 + "`um código comprido demais` e mais").count("`") % 2, 0)


class TheIdTest(Map):
    def test_the_ids_are_written_once_in_the_order_of_the_map_and_reading_writes_none(self):
        for feed in ("\n", "\r\n"):
            with self.subTest(repr(feed)):
                self.write({"F1": TODO, "F2": TODO}, [("P1", "um", "F1", "Casa"), ("P2", "dois", "F2", "Barco")],
                           [("Casa", "P1"), ("Barco", "P2"), ("0.1.0 Velho", "—")], feed=feed)
                was = self.road.read_bytes()
                self.assertIn("2 releases abertos ainda sem id", self.flow("--map"))
                self.assertEqual(self.road.read_bytes(), was)
                self.assertEqual([i for _, i, _ in self.rows(self.flow("--map", "--fix")).values()], ["L1", "L2"])
                now = self.road.read_bytes()
                self.assertEqual(now.count(b"\r\n"), was.count(b"\r\n"))
                self.assertIn("já tem o seu id", self.flow("--map", "--fix"))
                self.assertEqual(self.road.read_bytes(), now)

    def test_the_id_opens_the_release_and_stays_when_the_order_changes(self):
        self.three()
        self.flow("--map", "--fix")
        self.assertIn("### 📋 L2 Barco", self.flow("--pack", "l2"))
        self.road.write_text(self.road.read_text(encoding="utf-8") + "\n## Trilha\n\n| Ponteiro | Trilha |\n|---|---|\n| — | F3, F1, F2 |\n", encoding="utf-8")
        self.assertEqual([(k, v[1]) for k, v in self.rows().items()], [("Barco", "L2"), ("Casa", "L1")])
        self.assertIn("🚀 **L2 Barco**", self.flow())

    def test_a_new_release_takes_the_next_id_closed_ones_counted(self):
        self.three()
        self.flow("--map", "--fix")
        text = self.road.read_text(encoding="utf-8")
        self.road.write_text(re.sub(r"(\| 0\.1\.0 Velho \|.*)", lambda m: m[1].rstrip() + " L7 |", text), encoding="utf-8")
        self.accept({"F4": ["a"]}, release="Ponte")
        self.assertEqual(self.rows()["Ponte"][1], "L8")

    def test_an_id_written_twice_is_said_and_opens_neither(self):
        self.three()
        self.flow("--map", "--fix")
        self.road.write_text(self.road.read_text(encoding="utf-8").replace("| L2 |", "| L1 |"), encoding="utf-8")
        self.assertIn("Dois releases têm o mesmo id: L1", self.flow("--map"))
        self.assertIsNone(named(self.plan(), "L1"))

    def test_a_row_with_no_last_bar_is_read_back_the_same(self):
        self.three()
        text = self.road.read_text(encoding="utf-8")
        self.road.write_text(text.replace("| Casa | P1 | planned · x |", "| Casa | P1 | planned · x"), encoding="utf-8")
        self.flow("--map", "--fix")
        row = next(r for r in self.plan().rows if r["name"] == "Casa")
        self.assertEqual((row["packs"], row["sees"], row["id"]), (["P1"], "planned · x", "L1"))

    def test_two_releases_of_one_name_are_refused_and_nothing_is_written(self):
        self.write({"F1": TODO, "F2": TODO}, [("P1", "um", "F1", "Casa"), ("P2", "dois", "F2", "Casa")], [("Casa", "P1"), ("Casa", "P2")])
        was = self.road.read_bytes()
        self.assertIn("nada foi escrito", self.flow("--map", "--fix", ok=False))
        self.assertEqual(self.road.read_bytes(), was)


if __name__ == "__main__":
    unittest.main()
