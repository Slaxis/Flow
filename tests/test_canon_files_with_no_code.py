"""F253: a file with no code of its own (a docstring, comments, nothing) is not one the tests must reach."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_objects  # noqa: E402

sys.path.insert(0, str(test_objects.CANON.parent))
import canon_stats  # noqa: E402


class FilesWithNoCodeTest(test_objects.ObjectsTest):
    def reading(self, files):
        self.write(files)
        return canon_stats.analyze(str(self.root))["tests"]

    def test_a_folder_that_only_says_what_it_is_owes_no_test(self):
        found = self.reading({"app/__init__.py": '"""The app."""\n', "app/rules/__init__.py": '"""The rules."""\n# nothing here\n',
                               "app/empty/__init__.py": "", "app/rules/price.py": "def price():\n    return 1\n",
                               "tests/test_price.py": "from app.rules.price import price\n\n\ndef test_it():\n    assert price() == 1\n"})
        self.assertEqual((found["reached_ratio"], found["source_modules_in_graph"], found["untested_largest"]), (1.0, 1, []))

    def test_a_file_with_one_statement_still_owes_one(self):
        for line in ("X = 1", "import os", "pass"):
            with self.subTest(line):
                found = self.reading({"app/__init__.py": f'"""The app."""\n{line}\n', "tests/test_it.py": "def test_it():\n    assert True\n"})
                self.assertEqual((found["reached_ratio"], [f["file"] for f in found["untested_largest"]]), (0.0, ["app/__init__.py"]))

    def test_it_holds_in_a_language_read_by_data(self):
        found = self.reading({"a.js": "// what this folder is\n/* and why */\n", "b.js": "// it starts\nstart();\n", "c.gd": "# a note\n",
                               "d.gd": "# a node\nextends Node\n"})
        self.assertEqual(sorted(f["file"] for f in found["untested_largest"]), ["b.js", "d.gd"])

    def test_a_repo_with_nothing_but_words_has_no_share_to_say(self):
        self.assertIsNone(self.reading({"app/__init__.py": '"""The app."""\n'})["reached_ratio"])

    def test_code_no_test_reaches_still_reads_red(self):
        found = self.reading({"app/__init__.py": '"""The app."""\n', "app/a.py": "A = 1\n", "app/b.py": "B = 1\n",
                               "tests/test_a.py": "from app.a import A\n"})
        self.assertEqual(found["reached_ratio"], 0.5)


if __name__ == "__main__":
    unittest.main()
