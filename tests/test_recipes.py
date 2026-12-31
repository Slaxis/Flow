"""F236: a recipe is data the skills read. The example it shows is built here and measured by the canon."""
import importlib
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "skills" / "canon" / "scripts"
RECIPES = ROOT / "skills" / "canon" / "recipes"
sys.path.insert(0, str(SCRIPTS))
layers = importlib.import_module("canon.layers")

ROUTE = "from toolshed.container.container import Container\nfrom toolshed.lending.lender import Lender\n\n\ndef add_loan(box: Container):\n    return Lender(box.loans)\n"
APP = {  # what the first piece of the example would hold
    "toolshed/domain/loan.py": "class Loan:\n    pass\n",
    "toolshed/storage/loan_store.py": "from toolshed.domain.loan import Loan\n\n\nclass LoanStore:\n    def add(self, loan: Loan):\n        raise NotImplementedError\n",
    "toolshed/storage/sqlite_loan_store.py": "from toolshed.storage.loan_store import LoanStore\n\n\nclass SqliteLoanStore(LoanStore):\n    pass\n",
    "toolshed/settings/settings.py": "class Settings:\n    pass\n",
    "toolshed/lending/lender.py": "from toolshed.domain.loan import Loan\nfrom toolshed.storage.loan_store import LoanStore\n\n\nclass Lender:\n    def lend(self, loans: LoanStore):\n        loans.add(Loan())\n",
    "toolshed/container/container.py": "from toolshed.settings.settings import Settings\nfrom toolshed.storage.sqlite_loan_store import SqliteLoanStore\n\n\nclass Container:\n    def __init__(self, settings: Settings):\n        self.loans = SqliteLoanStore()\n",
    "toolshed/api/routes/loans.py": ROUTE,
    "toolshed/main.py": "from toolshed.api.routes import loans\n\n\ndef make_app():\n    return loans.add_loan\n",
    "tests/lending/test_lender.py": "from toolshed.lending.lender import Lender\n\n\ndef test_a_tool_is_lent():\n    assert Lender()\n",
}


def block(kind):
    text = (RECIPES / "web.md").read_text(encoding="utf-8")
    return re.search(rf"```{kind}\n(.*?)```", text, re.S).group(1)


class RecipeTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.tree = block("tree").split()

    def write(self, rel, text):
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def born(self, **changed):
        for rel in self.tree:
            name = "".join(w.title() for w in Path(rel).stem.split("_"))
            self.write(rel, APP.get(rel, "" if not rel.endswith(".py") or "__init__" in rel or "test" in rel or "routes" in rel
                                    else f"class {name}:\n    pass\n"))
        self.write(".flow/layers.toml", block("toml"))
        for rel, text in changed.items():
            self.write(rel, text)
        out = subprocess.run([sys.executable, str(SCRIPTS / "canon_stats.py"), str(self.root)], capture_output=True, encoding="utf-8")
        self.assertEqual(out.returncode, 0, out.stderr)
        return json.loads(out.stdout)

    def test_every_file_of_the_app_of_the_recipe_has_one_layer(self):
        self.write("layers.toml", block("toml"))
        order, globs = layers.load_layers(str(self.root / "layers.toml"))
        code = [f for f in self.tree if f.startswith("toolshed/") and f.endswith(".py") and f != "toolshed/__init__.py"]
        self.assertEqual({layers.layer_of(f, order, globs) for f in code}, set(order), "no file outside, no layer with no file")
        for f in code:
            self.assertEqual(sum(layers.layer_of(f, [name], globs) is not None for name in order), 1, f)
        self.assertLessEqual(set(APP), set(self.tree), "what is measured here is the tree of the recipe")

    def test_the_app_of_the_recipe_is_born_with_nothing_for_the_canon_to_name(self):
        found = self.born()
        self.assertGreaterEqual(found["graph"]["internal_edges"], len(APP) - 1, "with no import read, a count of 0 would say nothing")
        self.assertEqual((found["layers"]["violations"], found["summary"]["module_cycles"], found["graph"]["package_cycles"]), (0, 0, []))
        self.assertEqual((found["objects"]["files"], found["objects"]["folders"]), ([], []))

    def test_a_second_file_at_the_root_that_the_folders_import_closes_a_cycle(self):
        """Seen while the recipe was written: main and container side by side, and the canon named the cycle."""
        self.tree += ["toolshed/clock.py"]
        found = self.born(**{"toolshed/domain/loan.py": "from toolshed.clock import Clock\n\n\nclass Loan:\n    clock = Clock\n"})
        self.assertNotEqual(found["graph"]["package_cycles"], [])

    def test_an_import_against_the_order_of_the_recipe_is_named(self):
        found = self.born(**{"toolshed/domain/loan.py": "from toolshed.storage.loan_store import LoanStore\n\n\nclass Loan:\n    store = LoanStore\n"})
        self.assertGreater(found["layers"]["violations"], 0)

    def test_a_recipe_says_what_it_fits_the_size_the_layers_the_files_and_the_tests(self):
        for path in RECIPES.glob("*.md"):
            text = path.read_text(encoding="utf-8")
            for said in ("**It fits**", "**It does not fit**", "**The size expected at the end chooses the folders, at the start.**",
                         "**What is already built says when an inner layer enters.**", "May import", "The rule of the files",
                         "Where the tests enter", "The first piece", "words of the\nproject"):
                self.assertIn(said, text, path.name)

    def test_a_recipe_is_data_and_never_a_skill(self):
        for path in RECIPES.iterdir():
            self.assertEqual(path.suffix, ".md")
            self.assertFalse(path.read_text(encoding="utf-8").startswith("---"), "a header would make it a skill")
        for doc in ("skills/canon/SKILL.md", "skills/canon/references/principles.md", "docs/DESIGN.md", "README.md"):
            self.assertIn("recipes/", (ROOT / doc).read_text(encoding="utf-8"), doc)


if __name__ == "__main__":
    unittest.main()
