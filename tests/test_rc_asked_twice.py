"""Found by the hostile review of F111 (collision): the same request named twice in `--asked` is one request, the one
key of the plan. The verdict of the library lists "the requests that triage opened for it", and it lists R1 twice, in
the ledger and in the line the author reads."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_rc import Arcade  # noqa: E402


class ARequestNamedTwiceIsOneRequestTest(Arcade):
    def test_the_verdict_lists_each_request_once(self):
        sha = self.rc(1)
        self.move(self.one, "v0.3.0-rc1")
        out = self.notes(self.one, "--asked", "R1,R1")  # two notes of the test fell on the same request
        self.assertEqual(self.ledger(self.one)[-1]["rcs"],
                         {"lib": {"tag": "v0.3.0-rc1", "commit": sha, "ok": False, "requests": ["R1"]}})
        self.assertIn("🧪 lib `v0.3.0-rc1`: pediu R1\n", out)


if __name__ == "__main__":
    unittest.main()
