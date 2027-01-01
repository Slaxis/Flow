"""F251: the colon of a release's name is taken for the one that ends the step, in the workspace's column."""
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_packs_of_the_release import Written  # noqa: E402


class ColonInTheName(Written):
    def column(self, release, mode="auto"):
        self.write({"F1": ("dev", "")}, [("P1", "Casco", "F1", release), ("P2", "Vela", "", release)], [(release, "P1, P2")], mode)
        (self.dir / ".claude/flow-workspace.json").write_text(json.dumps({"title": "W", "projects": {"app": "."}}), encoding="utf-8")
        row = next(line for line in self.flow("--workspace").splitlines() if line.startswith("| app |"))
        return row.split("|")[-2].strip()

    def test_the_column_says_what_the_step_is(self):
        self.assertEqual(self.column("Barco"), "o pack P2 de Barco ainda não tem features")
        self.assertEqual(self.column("Fase 2: o mar"), "o pack P2 de Fase 2: o mar ainda não tem features")

    def test_no_mark_in_a_name_cuts_it_in_any_mode(self):
        for name in ("Fase 2: o mar", "Fase 2 · o mar", "Fase 2. O mar: a volta · fim"):
            with self.subTest(name):
                self.assertEqual(self.column(name), f"o pack P2 de {name} ainda não tem features")
                self.assertEqual(self.column(name, "manual"), f"`/roadmap unfold {name}`")


if __name__ == "__main__":
    unittest.main()
