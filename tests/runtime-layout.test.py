"""Verify explicit runtime layout selection without executing fixture files."""
from pathlib import Path
import runpy
import tempfile
import unittest

helpers = runpy.run_path(str(Path(__file__).resolve().parents[1] / "scripts/verify-website.py"))
resolve = helpers["resolve_runner"]
VerificationError = helpers["VerificationError"]


class RuntimeLayoutTests(unittest.TestCase):
    def test_absolute_installation_required(self):
        for home in ["", ".", "relative/slug"]:
            with self.subTest(home=home), self.assertRaises(VerificationError):
                resolve(home, "release")

    def test_explicit_layout_has_no_fallback(self):
        with tempfile.TemporaryDirectory(prefix="ssg-layout-") as temporary:
            home = Path(temporary)
            checkout = home / "target/release/slug"
            checkout.parent.mkdir(parents=True)
            checkout.write_text("fixture; never executed")
            checkout.chmod(0o700)
            self.assertEqual(resolve(str(home), "checkout"), checkout)
            with self.assertRaises(VerificationError):
                resolve(str(home), "release")
            release = home / "bin/slug"
            release.parent.mkdir()
            release.write_text("fixture; never executed")
            release.chmod(0o700)
            self.assertEqual(resolve(str(home), "release"), release)
            checkout.unlink()
            with self.assertRaises(VerificationError):
                resolve(str(home), "checkout")

    def test_nonexecutable_is_rejected(self):
        with tempfile.TemporaryDirectory(prefix="ssg-layout-") as temporary:
            release = Path(temporary) / "bin/slug"
            release.parent.mkdir()
            release.write_text("fixture; never executed")
            release.chmod(0o600)
            with self.assertRaises(VerificationError):
                resolve(temporary, "release")


if __name__ == "__main__":
    unittest.main()
