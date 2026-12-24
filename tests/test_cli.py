"""The command line and the commands the README tells people to run."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).parent.parent


def run(*args, cwd=ROOT):
    env = dict(os.environ)
    extra = str(ROOT / "src")
    env["PYTHONPATH"] = os.pathsep.join(filter(None, [extra, env.get("PYTHONPATH")]))
    return subprocess.run([sys.executable, *args], cwd=cwd, env=env,
                          capture_output=True, text=True, encoding="utf-8", timeout=60)


class TestCommands(unittest.TestCase):
    def test_unittest_finds_the_27_tests(self):
        out = run("-m", "unittest", "tests.test_cowboy", "tests.test_cowboy_reactor")
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn("Ran 27 tests", out.stderr)

    def test_watch_replays_a_bus_log(self):
        with tempfile.TemporaryDirectory() as d:
            log = Path(d) / "bus.jsonl"
            event = {"topic": "cast.observed", "source": "t", "ts": 1.0,
                     "data": {"model": "BROKEN", "success": False}}
            log.write_text((json.dumps(event) + "\n") * 3, encoding="utf-8")
            out = run("-m", "quilt_cowboy.cowboy", "watch",
                      "--state-dir", d, "--bus-log", str(log))
            self.assertEqual(out.returncode, 0, out.stderr)
            self.assertIn("Auto-retired: ['BROKEN']", out.stdout)

    def test_state_and_report_print(self):
        with tempfile.TemporaryDirectory() as d:
            for cmd in ("run", "report", "state"):
                out = run("-m", "quilt_cowboy.cowboy", cmd, "--state-dir", d)
                self.assertEqual(out.returncode, 0, f"{cmd}: {out.stderr}")


if __name__ == "__main__":
    unittest.main()
