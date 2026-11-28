"""Protect local files while refreshing a generated reference-theme installation."""
import json
from pathlib import Path
import runpy
import tempfile
import unittest
from unittest.mock import patch

REPO = Path(__file__).resolve().parents[1]
helpers = runpy.run_path(str(REPO / "scripts/prepare-reference-theme.py"))
prepare = helpers["prepare"]
VerificationError = helpers["VerificationError"]


class ThemeInstallTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="ssg-theme-install-")
        self.addCleanup(self.temporary.cleanup)
        self.project = Path(self.temporary.name)
        self.target = self.project / "themes/slug-docs"

    def execute(self, text="theme", fail=False):
        # Only the subprocess boundary is doubled: Slug validation requires the
        # configured working installation. These tests exercise publication.
        def run(command, **kwargs):
            if command[3] == "unpack":
                if fail:
                    raise helpers["subprocess"].CalledProcessError(1, command)
                destination = Path(command[-1])
                destination.mkdir()
                (destination / "theme.toml").write_text(text)
        with patch.object(helpers["subprocess"], "run", side_effect=run):
            prepare(Path("/unused-fixture-runner"), self.project)

    def test_install_and_refresh_preserve_project_files(self):
        original = self.project / "site.toml"
        original.write_text("authored")
        self.execute()
        self.execute("updated")
        self.assertEqual((self.target / "theme.toml").read_text(), "updated")
        self.assertEqual(original.read_text(), "authored")
        self.assertEqual(list((self.project / "themes").glob(".ssg-install-*")), [])

    def test_local_edit_or_added_file_refuses_refresh(self):
        self.execute()
        (self.target / "custom.css").write_text("keep me")
        with self.assertRaisesRegex(VerificationError, "local changes"):
            self.execute("updated")
        self.assertEqual((self.target / "custom.css").read_text(), "keep me")
        self.assertEqual((self.target / "theme.toml").read_text(), "theme")

    def test_unowned_directory_is_preserved(self):
        self.target.mkdir(parents=True)
        (self.target / "keep").write_text("authored")
        with self.assertRaisesRegex(VerificationError, "unowned"):
            self.execute()
        self.assertEqual((self.target / "keep").read_text(), "authored")

    def test_failed_extraction_preserves_previous_installation(self):
        self.execute()
        with self.assertRaises(helpers["subprocess"].CalledProcessError):
            self.execute("updated", fail=True)
        self.assertEqual((self.target / "theme.toml").read_text(), "theme")

    def test_symlinked_installation_is_rejected(self):
        self.target.parent.mkdir()
        self.target.symlink_to(self.project, target_is_directory=True)
        with self.assertRaisesRegex(VerificationError, "symlinks"):
            self.execute()

    def test_receipt_publication_failure_restores_previous_installation(self):
        self.execute()
        receipt = self.target.parent / ".slug-docs-install.json"
        previous = json.loads(receipt.read_text())
        with patch.object(helpers["os"], "replace", side_effect=OSError("fixture failure")):
            with self.assertRaises(OSError):
                self.execute("updated")
        self.assertEqual((self.target / "theme.toml").read_text(), "theme")
        self.assertEqual(json.loads(receipt.read_text()), previous)


if __name__ == "__main__":
    unittest.main()
