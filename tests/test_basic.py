import tempfile
import unittest
from pathlib import Path

from open_source_launchkit.cli import audit, init


class OpenSourceLaunchKitTests(unittest.TestCase):
    def test_init_creates_launch_files(self):
        with tempfile.TemporaryDirectory() as directory:
            result = init(directory)

            self.assertEqual(result["missing"], [])
            self.assertTrue((Path(directory) / "README.md").exists())
            self.assertTrue((Path(directory) / ".github/workflows/ci.yml").exists())

    def test_init_does_not_overwrite_by_default(self):
        with tempfile.TemporaryDirectory() as directory:
            readme = Path(directory) / "README.md"
            readme.write_text("custom", encoding="utf-8")

            result = init(directory)

            self.assertIn("README.md", result["skipped"])
            self.assertEqual(readme.read_text(encoding="utf-8"), "custom")

    def test_force_overwrites_existing_files(self):
        with tempfile.TemporaryDirectory() as directory:
            readme = Path(directory) / "README.md"
            readme.write_text("custom", encoding="utf-8")

            init(directory, force=True)

            self.assertIn("#", readme.read_text(encoding="utf-8"))

    def test_audit_scores_missing_files(self):
        with tempfile.TemporaryDirectory() as directory:
            result = audit(directory)

            self.assertEqual(result["score"], 0)
            self.assertTrue(result["missing"])


if __name__ == "__main__":
    unittest.main()
