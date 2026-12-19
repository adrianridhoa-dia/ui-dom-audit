import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "ui_audit.py"
FIXTURES = ROOT / "tests" / "fixtures"


def run_audit(path):
    return subprocess.run(
        [sys.executable, str(SCRIPT), str(path)],
        capture_output=True,
        text=True,
        encoding="utf-8",
    )


class UiAuditCliTest(unittest.TestCase):
    def test_clean_fixture_passes(self):
        proc = run_audit(FIXTURES / "clean.html")
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn("RESULT: PASS", proc.stdout)
        self.assertIn("Missing IDs in DOM  : none", proc.stdout)
        self.assertIn("Missing functions   : none", proc.stdout)

    def test_broken_fixture_fails_with_details(self):
        proc = run_audit(FIXTURES / "broken.html")
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertIn("RESULT: FAIL", proc.stdout)
        self.assertIn("missingId", proc.stdout)
        self.assertIn("notDefined", proc.stdout)
        self.assertIn("WARN", proc.stdout)

    def test_missing_file_returns_2(self):
        proc = run_audit(FIXTURES / "does_not_exist.html")
        self.assertEqual(proc.returncode, 2)
        self.assertIn("file not found", proc.stderr.lower())


if __name__ == "__main__":
    unittest.main()
