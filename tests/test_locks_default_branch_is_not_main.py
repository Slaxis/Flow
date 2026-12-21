"""Found by the hostile review of T70 (collision, two things under one key): a ruleset that covers `~DEFAULT_BRANCH`
is read as one that covers `main`. `locks.py` never asks GitHub which branch is the default one (`default` of `locks`
is always `refs/heads/main`), so in a repo whose default branch is `dev` or `master` (`--repo o/name`, "about another
one", or this one the day its default moves to `dev`) the ruleset protects that branch, `main` takes a forced push,
and the line "`main` takes no forced push and no deletion" says `on`, with 0 at the end."""
import subprocess
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_locks  # noqa: E402
from test_locks import LOCKS, MAIN, TAGS, locks  # noqa: E402


class TheDefaultBranchIsNotMainTest(unittest.TestCase):
    serve = test_locks.AskedTest.serve

    def test_a_ruleset_of_the_default_branch_is_no_lock_of_main_when_the_default_is_dev(self):
        api, _ = self.serve({"/repos/o/n": (200, {"full_name": "o/n", "default_branch": "dev"}),
                             "/repos/o/n/rulesets": (200, [MAIN, TAGS]),  # MAIN includes only ~DEFAULT_BRANCH
                             "/repos/o/n/private-vulnerability-reporting": (200, {"enabled": True})})
        out = subprocess.run([sys.executable, str(LOCKS), "--api", api, "--repo", "o/n"], capture_output=True,
                             text=True, encoding="utf-8")
        first = out.stdout.splitlines()[0]
        self.assertFalse(first.startswith("on") and "`main`" in first,
                         f"the default branch is dev, nothing covers main, and it says: {first}")

    def test_the_line_named_main_is_not_on_by_what_covers_another_default_branch(self):
        name, state, _ = locks.locks([], [MAIN, TAGS], {"enabled": True})[0]  # GitHub: no rule holds on `main`
        self.assertFalse(state == "on" and "`main`" in name, f"{state}: {name}")


if __name__ == "__main__":
    unittest.main()
