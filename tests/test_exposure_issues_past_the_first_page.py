"""Found by the hostile review of T71 (promise): only the first 100 issues (and pull requests, which GitHub lists with
them) are read, the newest first. The owner opened the last 100 and someone else an older one: it says `issues 0`, as
if GitHub had said so, and no word asks about --stranger."""
import http.server
import json
import sys
import threading
import unittest
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_exposure  # noqa: E402

ISSUES = [{"user": {"login": "o"}}] * 100 + [{"user": {"login": "other"}}]


class IssuesPastTheFirstPageTest(unittest.TestCase):
    setUp, run_it = test_exposure.ExposureTest.setUp, test_exposure.ExposureTest.run_it

    def serve(self, answers):
        """GitHub's pages: `per_page` and `page`, and the `Link` to the next one."""
        class Handler(http.server.BaseHTTPRequestHandler):
            def do_GET(self):
                url = urlsplit(self.path)
                asked = {k: v[0] for k, v in parse_qs(url.query).items()}
                size, page = min(int(asked.get("per_page", 30)), 100), int(asked.get("page", 1))
                body = answers[url.path][1]
                self.send_response(200)
                if isinstance(body, list):
                    if len(body) > size * page:
                        self.send_header("Link", f'<http://{self.headers["Host"]}{url.path}?state=all&per_page={size}'
                                                 f'&page={page + 1}>; rel="next"')
                    body = body[size * (page - 1):size * page]
                self.end_headers()
                self.wfile.write(json.dumps(body).encode("utf-8"))

            def log_message(self, *args):
                pass

        server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(lambda: (server.shutdown(), server.server_close()))
        return f"http://127.0.0.1:{server.server_address[1]}", []

    def test_the_issue_of_someone_else_on_the_second_page_is_never_a_zero(self):
        out = self.run_it("--cloners", "0", answers={**test_exposure.QUIET, "/repos/o/n/issues": (200, ISSUES)})
        self.assertNotIn("issues 0", out)


if __name__ == "__main__":
    unittest.main()
