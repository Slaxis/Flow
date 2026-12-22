"""Found by the hostile review of T71 (promise): `origin` written as `ssh://git@github.com/o/n.git`, the long form of
the ssh address, is refused with "`origin` is not a GitHub repo", and nothing is measured."""
import contextlib
import io
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_exposure  # noqa: E402
from test_exposure import exposure  # noqa: E402


class OriginBySshUrlTest(unittest.TestCase):
    serve = test_exposure.ExposureTest.serve

    def test_the_long_form_of_the_ssh_address_is_a_github_repo(self):
        api, seen = self.serve(test_exposure.QUIET)
        for url in ("git@github.com:o/n.git", "ssh://git@github.com/o/n.git"):
            with self.subTest(url), tempfile.TemporaryDirectory() as d:
                said = io.StringIO()
                origin = subprocess.CompletedProcess([], 0, stdout=url + "\n")
                with mock.patch.object(exposure.subprocess, "run", return_value=origin), \
                        contextlib.redirect_stdout(said), contextlib.redirect_stderr(said):
                    code = exposure.main(["--api", api, "--ledger", str(Path(d) / "l.jsonl"), "--dry-run"])
                self.assertEqual(code, 0, said.getvalue())


if __name__ == "__main__":
    unittest.main()
