"""Found by the hostile review of T71 (promise): the connection falls in the middle of GitHub's answer. Python raises
`IncompleteRead`, which is no `OSError`, so the command stops with a traceback: the numbers that did not come are not
`?`, and the traffic typed is not written."""
import http.server
import sys
import threading
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_exposure  # noqa: E402


class AnAnswerCutInTheMiddleTest(unittest.TestCase):
    setUp, run_it = test_exposure.ExposureTest.setUp, test_exposure.ExposureTest.run_it
    lines = test_exposure.ExposureTest.lines

    def serve(self, answers):
        class Handler(http.server.BaseHTTPRequestHandler):
            def do_GET(self):
                self.send_response(200)
                self.send_header("Content-Length", "1000")
                self.end_headers()
                self.wfile.write(b'{"stargazers_count": 3,')

            def log_message(self, *args):
                pass

        server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(lambda: (server.shutdown(), server.server_close()))
        return f"http://127.0.0.1:{server.server_address[1]}", []

    def test_a_number_cut_on_the_way_is_unknown_and_the_traffic_is_written(self):
        self.assertIn("cloners 3, visitors 8, stars ?, forks ?, issues ?",
                      self.run_it("--cloners", "3", "--visitors", "8"))
        self.assertEqual(self.lines()[0]["cloners"], 3)


if __name__ == "__main__":
    unittest.main()
