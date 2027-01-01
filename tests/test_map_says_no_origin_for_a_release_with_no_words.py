"""The map shows what one will notice without where it came from, also in the row /pack writes when nobody said what one will notice."""
import unittest

import test_packs_of_the_release as base


class NoWordsTest(base.Written):
    def flow(self, *args, sent=None, ok=True):
        """A proposal that does not say what one will notice."""
        return super().flow(*args, sent={k: v for k, v in sent.items() if k != "sees"} if sent else None, ok=ok)

    def test_the_date_of_the_cut_is_not_what_one_will_notice(self):
        self.write({"F1": base.TODO})
        self.propose({"F1": ["a"]})
        self.flow("--pack", "yes")
        self.assertRegex(self.road.read_text(encoding="utf-8"), r"\| Barco \| P1 \| planned · [\d-]+ · +\|", "the setup: what /pack wrote")
        row = next(line for line in self.flow("--map").splitlines() if "Barco" in line and line.startswith("|"))
        self.assertEqual(row.strip("|").split("|")[3].strip(), "", row)


if __name__ == "__main__":
    unittest.main()
