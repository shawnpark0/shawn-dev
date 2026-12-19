"""Check the public example. No network, third-party packages or release access."""
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ALLOWED = {
    "README.md", "checks.py", ".github/workflows/check.yml",
    ".github/pull_request_template.md", ".github/ISSUE_TEMPLATE/change.md",
    "docs/verification.md",
}

def acceptable(required, observed):
    return bool(required) and all(observed.get(k) == "pass" for k in required)

class Checks(unittest.TestCase):
    def test_missing_or_failed_checks_block(self):
        for status in ("pending", "missing", "skipped", "failed", None):
            self.assertFalse(acceptable(["start"], {"start": status}))
        self.assertFalse(acceptable([], {}))
        self.assertFalse(acceptable(["start", "restore"], {"start": "pass"}))

    def test_success(self):
        self.assertTrue(acceptable(["start", "restore"], {"start": "pass", "restore": "pass"}))

    def test_recovery_documented(self):
        notes = (ROOT / "docs/verification.md").read_text("utf-8")
        self.assertIn("## 복구 확인", notes)

    def test_repository_scope(self):
        names = subprocess.check_output(["git","ls-files","-z"],cwd=ROOT).decode().split("\0")
        self.assertTrue(set(names[:-1]).issubset(ALLOWED), "Review public file list")
        for f in ("README.md", ".github/pull_request_template.md", ".github/ISSUE_TEMPLATE/change.md"):
            self.assertGreater(len((ROOT/f).read_text("utf-8").strip()), 40)

if __name__ == "__main__":
    unittest.main(verbosity=2)
