"""scripts/locks.py (T70): which lock of the repo is on, from what GitHub answers. No test here asks the network:
a server on this machine answers in GitHub's place."""
import http.server
import json
import subprocess
import sys
import threading
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
LOCKS = REPO / "scripts" / "locks.py"
sys.path.insert(0, str(LOCKS.parent))
import locks  # noqa: E402

MAIN = {"id": 1, "name": "main", "target": "branch", "enforcement": "active",
        "conditions": {"ref_name": {"include": ["~DEFAULT_BRANCH"], "exclude": []}},
        "rules": [{"type": "deletion"}, {"type": "non_fast_forward"}, {"type": "creation"}]}
TAGS = {"id": 2, "name": "releases", "target": "tag", "enforcement": "active",
        "conditions": {"ref_name": {"include": ["refs/tags/v*"], "exclude": []}},
        "rules": [{"type": "deletion"}, {"type": "update"}]}


ON_MAIN = [{"type": "deletion", "ruleset_id": 1}, {"type": "non_fast_forward", "ruleset_id": 1}]


def states(rulesets, reporting, on_main=ON_MAIN):
    return [state for _, state, _ in locks.locks(on_main, rulesets, reporting)]


class LocksTest(unittest.TestCase):
    def test_locks_says_which_lock_is_on_from_what_github_answers(self):
        self.assertEqual(states([MAIN, TAGS], {"enabled": True}), ["on", "on", "on"])
        self.assertEqual(states([MAIN], {"enabled": False}), ["on", "off", "off"])
        self.assertEqual(states([], {"enabled": True}, on_main=[{"type": "deletion"}]), ["off", "off", "on"])
        self.assertEqual(states([MAIN, TAGS], {"enabled": True}, on_main=[]), ["off", "on", "on"],
                         "a ruleset is no lock of `main` by its name: GitHub says what holds there")

    def test_a_ruleset_that_is_not_enforced_or_covers_something_else_is_no_lock(self):
        for change in ({"enforcement": "disabled"}, {"enforcement": "evaluate"}, {"target": "branch"},
                       {"conditions": {"ref_name": {"include": ["refs/tags/rc*"], "exclude": []}}},
                       {"conditions": {"ref_name": {"include": ["~ALL"], "exclude": ["refs/tags/v*"]}}},
                       {"rules": [{"type": "deletion"}]}, {"rules": None}, {"conditions": None}):
            self.assertEqual(states([MAIN, {**TAGS, **change}], {"enabled": True})[1], "off", change)
        both = [{**TAGS, "rules": [{"type": "deletion"}]}, {**TAGS, "id": 3, "rules": [{"type": "update"}]}]
        self.assertEqual(states([MAIN, *both], {"enabled": True})[1], "on", "two rulesets forbid it together")

    def test_a_star_of_a_pattern_stops_at_a_slash_as_it_does_for_github(self):
        # GitHub reads a pattern as a path: `*` is no `/`, and `**/` is any number of folders.
        def tags(*include):
            return states([MAIN, {**TAGS, "conditions": {"ref_name": {"include": list(include), "exclude": []}}}], {})[1]
        for pattern in ("refs/tags/v*", "refs/tags/*", "refs/**/*", "refs/tags/v?.*", "~ALL"):
            self.assertEqual(tags(pattern), "on", pattern)
        for pattern in ("refs/*", "*", "refs/tags", "refs/heads/*", "refs/tags/v", "refs/tags/v?"):
            self.assertEqual(tags(pattern), "off", pattern)

    def test_a_ruleset_with_no_name_is_still_named_in_the_reason(self):
        (_, _, why), = [l for l in locks.locks(ON_MAIN, [{**TAGS, "name": ""}], {}) if "tag" in l[0]]
        self.assertNotIn("no active ruleset covers it", why)
        self.assertIn("ruleset 2", why)

    def test_locks_says_it_could_not_ask_instead_of_saying_off(self):
        self.assertEqual(states("GitHub answered 403", "GitHub answered 403", on_main="GitHub answered 403"), ["?", "?", "?"])
        self.assertEqual(states([MAIN, TAGS], {"message": "Not Found"}), ["on", "on", "?"])
        self.assertEqual(states([MAIN, TAGS], {"enabled": "yes"})[2], "?", "only true and false are an answer")

    def test_the_repo_is_read_from_a_github_remote_and_from_nothing_else(self):
        for url in ("https://github.com/Owner/Name", "https://github.com/Owner/Name.git", "git@github.com:Owner/Name.git"):
            self.assertEqual(locks.repo_of(url), "Owner/Name")
        for url in ("", None, "https://example.com/Owner/Name", "https://github.com/Owner", "https://github.com/a/b/c",
                    "https://github.com/a/b?x=1"):
            self.assertIsNone(locks.repo_of(url))


class AskedTest(unittest.TestCase):
    """The command, whole, against a server of this machine."""

    def serve(self, answers):
        class Handler(http.server.BaseHTTPRequestHandler):
            seen = []

            def do_GET(self):
                Handler.seen.append((self.path, self.headers.get("Authorization")))
                status, body = answers.get(self.path.partition("?")[0], (404, {"message": "Not Found"}))
                self.send_response(status)
                self.end_headers()
                self.wfile.write(json.dumps(body).encode("utf-8"))

            def log_message(self, *args):
                pass

        server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(lambda: (server.shutdown(), server.server_close()))
        return f"http://127.0.0.1:{server.server_address[1]}", Handler.seen

    def run_locks(self, api, *args):
        return subprocess.run([sys.executable, str(LOCKS), "--api", api, "--repo", "o/n", *args], capture_output=True,
                              text=True, encoding="utf-8")

    def test_every_lock_on_ends_with_0_and_sends_no_login(self):
        listed = [{k: v for k, v in r.items() if k != "rules"} for r in (MAIN, TAGS)]  # the list may come without rules
        api, seen = self.serve({"/repos/o/n/rules/branches/main": (200, ON_MAIN),
                                "/repos/o/n/rulesets": (200, listed), "/repos/o/n/rulesets/1": (200, MAIN),
                                "/repos/o/n/rulesets/2": (200, TAGS),
                                "/repos/o/n/private-vulnerability-reporting": (200, {"enabled": True})})
        out = self.run_locks(api)
        self.assertEqual((out.returncode, out.stderr), (0, ""))
        self.assertEqual([line[:2] for line in out.stdout.splitlines()], ["on", "on", "on"])
        self.assertEqual({login for _, login in seen}, {None})

    def test_a_lock_off_ends_with_1_and_an_answer_that_did_not_come_is_a_question_mark(self):
        api, _ = self.serve({"/repos/o/n/rules/branches/main": (200, ON_MAIN), "/repos/o/n/rulesets": (200, [MAIN]),
                             "/repos/o/n/private-vulnerability-reporting": (403, {"message": "no"})})
        out = self.run_locks(api)
        self.assertEqual(out.returncode, 1)
        self.assertEqual([line.split()[0] for line in out.stdout.splitlines()], ["on", "off", "?"])
        self.assertIn("GitHub answered 403", out.stdout)
        refused = self.run_locks("http://127.0.0.1:1")
        self.assertEqual(refused.returncode, 1)
        self.assertEqual([line.split()[0] for line in refused.stdout.splitlines()], ["?", "?", "?"])

    def test_an_empty_answer_is_an_answer_that_did_not_come_with_its_reason(self):
        api, _ = self.serve({"/repos/o/n/rules/branches/main": (200, None), "/repos/o/n/rulesets": (200, None),
                             "/repos/o/n/private-vulnerability-reporting": (200, None)})
        self.assertEqual(locks.ask(api, "o/n", "/rulesets"), (None, "GitHub answered nothing"))
        out = self.run_locks(api)
        self.assertEqual([line.split()[0] for line in out.stdout.splitlines()], ["?", "?", "?"])
        self.assertNotIn("None", out.stdout)

    def test_a_name_that_is_not_a_repo_is_refused_before_anything_is_asked(self):
        api, seen = self.serve({})
        out = subprocess.run([sys.executable, str(LOCKS), "--api", api, "--repo", "o/n/../../x"], capture_output=True,
                             text=True, encoding="utf-8")
        self.assertEqual(out.returncode, 2)
        self.assertEqual(seen, [])


if __name__ == "__main__":
    unittest.main()
