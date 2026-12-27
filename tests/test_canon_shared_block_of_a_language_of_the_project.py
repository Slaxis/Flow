"""Found by the hostile review of languages.py (promise): a library shares its `ids` for a language that the project
brings, and Flow has not. The libraries are read before the project's languages, so the block is dropped in silence."""
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_canon  # noqa: E402


class ASharedBlockOfALanguageOfTheProjectTest(unittest.TestCase):
    setUp, tearDown = test_canon.CanonTest.setUp, test_canon.CanonTest.tearDown
    write, deps = test_canon.CanonTest.write, test_canon.CanonTest.deps

    def test_the_block_a_library_shares_reaches_a_language_the_project_brings(self):
        ids = {"pattern": r'"([a-z]+(?:\.[a-z]+)+)"', "parts": 2}
        own = ".claude/canon/languages/lua.json"
        self.write({".gitmodules": '[submodule "a"]\n\tpath = libs/engine\n',
                    "libs/engine/" + own: json.dumps({"name": "lua", "extensions": [".lua"], "ids": ids, "shared": ["ids"]}),
                    own: json.dumps({"name": "lua", "extensions": [".lua"], "comment": "--"})})
        lang = {l["name"]: l for l in test_canon.canon.languages.load_languages(str(self.root))}["lua"]
        self.assertEqual(lang.get("ids"), ids)


if __name__ == "__main__":
    unittest.main()
