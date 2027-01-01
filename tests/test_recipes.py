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


class Project(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.tree = block("tree").split()

    def write(self, rel, text):
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")


class RecipeTest(Project):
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

    def test_what_draws_a_page_loose_beside_who_adds_the_routes_closes_a_cycle_the_order_does_not_see(self):
        """F255: seen in the start of T107. In `api/pages`, as the recipe has it, there is none."""
        adds = "from toolshed.api.routes import loans\n\n\nclass Application:\n    routes = [loans.add_loan]\n"
        draws = "class ShelfPage:\n    pass\n"
        for page, cycles in (("toolshed/api/shelf_page.py", 1), ("toolshed/api/pages/shelf_page.py", 0)):
            with self.subTest(page):
                module = page.removesuffix(".py").replace("/", ".")
                found = self.born(**{"toolshed/api/application.py": adds, page: draws,
                                     "toolshed/api/routes/loans.py": f"from {module} import ShelfPage\n" + ROUTE.replace("Lender(box.loans)", "ShelfPage(Lender(box.loans))")})
                self.assertEqual((len(found["graph"]["package_cycles"]), found["layers"]["violations"]), (cycles, 0))
                (self.root / page).unlink()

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


class GrownTest(Project):
    """F238: a project with everything in one file is led to its recipe by the order of the layers, from the bottom up."""

    def moved(self, layers):
        """The app with these layers in their folders, and all the rest still in the file on top."""
        for old in [p for p in self.root.rglob("*") if p.is_file()]:
            old.unlink()
        inside = lambda rel: any(rel.startswith(f"toolshed/{name}/") for name in layers)
        rest = [rel for rel in APP if rel.startswith("toolshed/") and not inside(rel)]
        module = lambda rel: rel.removesuffix(".py").replace("/", ".")
        body, out = [], [rel for rel in APP if inside(rel)]
        for rel in rest:
            body += [line for line in APP[rel].splitlines() if not any(line.startswith(f"from {module(r)} ") for r in rest)]
        self.write("toolshed/main.py", "\n".join(line for line in body if line != "from toolshed.api.routes import loans" or layers and "api" in layers) + "\n")
        for rel in out:  # what it needs and was not moved is still in the file it came from
            self.write(rel, re.sub(r"from ([\w.]+) import", lambda m: f"from {'toolshed.main' if m[1] in map(module, rest) else m[1]} import", APP[rel]))
        for folder in {p for rel in out for p in Path(rel).parents if p != Path(".")}:
            self.write(f"{folder.as_posix()}/__init__.py", "")
        self.write("toolshed/__init__.py", "")
        self.write(".flow/layers.toml", "order = " + json.dumps([*layers, "main"]) + "\n\n[layers]\n"
                   + "".join(f'{name} = ["toolshed/{name}/**"]\n' for name in layers) + 'main = ["toolshed/main.py"]\n')
        run = subprocess.run([sys.executable, str(SCRIPTS / "canon_stats.py"), str(self.root)], capture_output=True, encoding="utf-8")
        self.assertEqual(run.returncode, 0, run.stderr)
        return json.loads(run.stdout)

    def order(self):
        self.write("layers.toml", block("toml"))
        order, _ = layers.load_layers(str(self.root / "layers.toml"))
        return [name for name in order if name != "main" and any(rel.startswith(f"toolshed/{name}/") for rel in APP)]

    def test_each_folder_taken_out_from_the_bottom_up_leaves_no_import_against_the_order(self):
        order = self.order()
        self.assertEqual(order, ["domain", "settings", "storage", "lending", "container", "api"])
        mixed = []
        for n in range(len(order) + 1):
            with self.subTest(order[:n]):
                found = self.moved(order[:n])
                self.assertEqual((found["layers"]["violations"], found["summary"]["module_cycles"], found["graph"]["package_cycles"]), (0, 0, []))
                self.assertGreaterEqual(found["graph"]["internal_edges"], n, "the imports were read")
                mixed.append(sum(f["file"].endswith("main.py") for f in found["objects"]["files"]))
        self.assertEqual((mixed[0], mixed[-1]), (1, 0), "the file with everything is named at the start, and nothing at the end")

    def test_from_the_top_down_the_first_folder_closes_a_cycle(self):
        found = self.moved(["container"])
        self.assertNotEqual(found["summary"]["module_cycles"], 0)

    def test_the_remedy_starts_from_the_recipe_and_says_when_none_fits(self):
        remedy = " ".join((ROOT / "skills" / "canon" / "remedies" / "modularize.md").read_text(encoding="utf-8").split())
        self.assertLess(remedy.index("## 3. The shape"), remedy.index("## 4. The domain"))
        for said in ("**everything in few files**: here the graph is quiet", "`../recipes/`", "`recipe: web`", "**It fits**", "none fits → say it in one line and go on with section 4", "from the bottom up",
                     "has **today**", "Return the steps as small items for `/roadmap`, never as code"):
            self.assertIn(said, remedy)
        self.assertIn("starts from the recipe", (ROOT / "skills" / "canon" / "SKILL.md").read_text(encoding="utf-8"))


class DoctorTest(Project):
    """F238: the doctor names where the remedy of the tangled parts leads."""

    def said(self, flow, measures=None, code="en"):
        self.write(".claude/flow.json", json.dumps({"title": "T", "ids": "F", "language": code}))
        if flow is not None:
            self.write(".claude/flow.md", flow)
        self.write(".claude/flow-ledger.jsonl", json.dumps({"kind": "canon", "release": "One", "version": "0.1.0", "summary": measures or {"module_cycles": 2}}) + "\n")
        out = subprocess.run([sys.executable, str(ROOT / "skills" / "flow" / "scripts" / "flow.py"), "--doctor"], cwd=self.root,
                             capture_output=True, encoding="utf-8")
        self.assertEqual(out.returncode, 0, out.stderr)
        return out.stdout

    def test_the_doctor_names_the_recipe_of_the_project(self):
        for flow in ("recipe: web, size app", "- **Recipe:** `web`", "- **Recipe**: web, size app", "* `recipe: web, size page`. The folders: a, b."):
            with self.subTest(flow):
                self.assertIn("lead to the arrangement of a web app (`recipe: web`)", self.said(f"# T\n\n{flow}\n"))
        self.assertIn("um app web", self.said("recipe: web\n", code="pt"))

    def test_with_none_named_it_says_which_ones_there_are_and_with_none_that_fits_nothing(self):
        self.assertIn("(today: a web app)", self.said(None))
        self.assertIn("(today: a web app)", self.said("# T\n"))
        self.assertIn("the recipe `game`, which Flow does not have", self.said("recipe: game\n"))
        start = (ROOT / "skills" / "flow" / "SKILL.md").read_text(encoding="utf-8")
        form = re.search(r"With no recipe, that line is `([^`]+)`", " ".join(start.split()))[1]
        for flow in (form, f"- **{form}**", f"{form}. No ready arrangement fits a game."):
            self.assertNotIn("🧩", self.said(f"# T\n\n{flow}\n"), "the form the start writes is the one the doctor reads")

    def test_another_use_of_the_word_neither_names_a_recipe_nor_hides_the_one_of_the_project(self):
        for other in ("- **`--subagents` recipe:** worktrees, one for each feature", "Subagents recipe: worktrees", "build recipe: npm",
                      "## Subagents\n\nRecipe: worktrees, one for each feature."):
            with self.subTest(other):
                self.assertIn("(today: a web app)", self.said(f"# T\n\n{other}\n"))
                self.assertIn("(`recipe: web`)", self.said(f"# T\n\n{other}\n\nrecipe: web, size app\n"))

    def test_the_name_is_read_whole(self):
        self.assertIn("the recipe `web scraper`, which Flow does not have", self.said("recipe: web scraper, size app\n"))

    def test_a_treatment_with_no_tangled_part_says_nothing_of_it(self):
        self.assertNotIn("🧩", self.said("recipe: web\n", {"dead_candidates": 40}))

    def test_every_recipe_has_its_name_in_every_language(self):
        for path in (ROOT / "skills" / "flow" / "lang").glob("*.json"):
            texts = json.loads(path.read_text(encoding="utf-8"))["texts"]
            self.assertEqual({f"recipe.{r.stem}" for r in RECIPES.glob("*.md")} - set(texts), set(), path.name)


class StartTest(Project):
    """F237: the start picks the recipe, says it in one line of the plan, and the first piece is born in it."""

    def start(self):
        text = (ROOT / "skills" / "flow" / "SKILL.md").read_text(encoding="utf-8")
        return " ".join(text[text.index("**No project here yet**"):text.index("**The answers are of this project.**")].split())

    def test_the_plan_says_how_it_is_arranged_in_everyday_words_and_does_not_ask(self):
        start = self.start()
        for said in ("picked by what the project is, never asked", "whose **It fits** holds", "with no name of the recipe, of a technology or of a file",
                     "take the size expected at the end from the wish"):
            self.assertIn(said, start)
        for named in re.findall(r"`(\w+\.md)`, a web app", start):
            self.assertTrue((RECIPES / named).is_file(), named)
        for code, line in (("en", "How it is arranged"), ("pt", "Como fica arrumado")):
            words = json.loads((ROOT / "skills" / "flow" / "lang" / f"{code}.json").read_text(encoding="utf-8"))
            self.assertEqual(words["report"]["arranged"], line)

    def test_no_kind_fits_no_recipe_and_it_says_so(self):
        for said in ("No recipe fits → none is used, and none is bent to fit. The line says so", "A repo that already has code gets neither",
                     "With no recipe, that line is `recipe: none`, in these words, and there is no `layers.toml`"):
            self.assertIn(said, self.start())

    def test_the_recipe_is_written_before_the_first_piece_and_the_feature_reads_it(self):
        start = self.start()
        self.assertLess(start.index("The recipe is written before the first piece"), start.index("Then section 0 with the wish"))
        self.assertIn("`recipe: web, size app`", start)
        feature = (ROOT / "skills" / "feature" / "SKILL.md").read_text(encoding="utf-8")
        for said in ("canon/recipes/web.md", "a project with a recipe is built in it", "in the same commit"):
            self.assertIn(said, " ".join(feature.split()))

    def test_a_first_piece_with_the_words_of_another_project_is_in_layers_with_no_violation(self):
        """What the start leaves for a wish of another subject: the block of the recipe with its names, and only the folders of the size."""
        def named(text):
            return text.replace("toolshed", "bookclub").replace("lending", "voting").replace("lender", "ballot").replace("Lender", "Ballot")
        flow = subprocess.run([sys.executable, str(ROOT / "skills" / "flow" / "scripts" / "flow.py"), "--preset", "indie"],
                              capture_output=True, encoding="utf-8")
        self.write(".claude/flow.json", flow.stdout)
        kept = [line for line in named(block("toml")).splitlines() if not line.startswith("reminders")]
        self.write(".flow/layers.toml", "\n".join(kept).replace('"reminders", ', "") + "\n")
        for rel in [f for f in self.tree if f.endswith("__init__.py") and "reminders" not in f]:
            self.write(named(rel), "")
        for rel, text in APP.items():
            self.write(named(rel), named(text))
        out = subprocess.run([sys.executable, str(SCRIPTS / "canon_stats.py"), str(self.root)], capture_output=True, encoding="utf-8")
        found = json.loads(out.stdout)
        self.assertEqual((found["layers"]["violations"], found["graph"]["package_cycles"], found["objects"]["folders"]), (0, [], []))
        self.assertGreater(found["graph"]["internal_edges"], 5)
        self.assertNotIn("reminders", found["layers"]["files_per_layer"])
        self.assertIn("voting", found["layers"]["files_per_layer"], "the layers have the names of the project")


if __name__ == "__main__":
    unittest.main()
