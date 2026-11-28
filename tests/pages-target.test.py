"""Check Pages mount selection and GitHub output serialization."""
import json
import os
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/pages-target.py"
target = runpy.run_path(str(SCRIPT))["target"]


class PagesTargetTests(unittest.TestCase):
    def test_supported_mounts(self):
        self.assertEqual(target("https://sluglang.github.io/ssg/"), {
            "config": "site-github.toml", "base_path": "/ssg", "canonical": "https://sluglang.github.io/ssg/"})
        self.assertEqual(target("http://ssg.sluglang.org"), {
            "config": "site.toml", "base_path": "", "canonical": "https://ssg.sluglang.org/"})

    def test_unexpected_mounts_are_rejected(self):
        for url in ["", "https://sluglang.github.io/", "https://other.test/ssg/",
                    "https://babyman.github.io/ssg/",
                    "https://ssg.sluglang.org/wrong/", "https://sluglang.github.io/ssg//",
                    "https://ssg.sluglang.org/?x=1", "https://ssg.sluglang.org/#anchor",
                    "https://ssg.sluglang.org/?", "https://ssg.sluglang.org:443/",
                    "https://user@ssg.sluglang.org/", "ftp://ssg.sluglang.org/",
                    " https://ssg.sluglang.org/", "https://ssg.sluglang.org/\n"]:
            with self.subTest(url=url), self.assertRaises(ValueError):
                target(url)

    def test_action_outputs_and_nonzero_failure(self):
        with tempfile.TemporaryDirectory(prefix="ssg-pages-target-") as temporary:
            output = Path(temporary) / "outputs"
            environment = dict(os.environ, GITHUB_OUTPUT=str(output))
            result = subprocess.run([sys.executable, str(SCRIPT), "https://sluglang.github.io/ssg/"],
                                    env=environment, capture_output=True, text=True, check=True)
            selected = json.loads(result.stdout)
            self.assertEqual(output.read_text(), "".join(f"{key}={value}\n" for key, value in selected.items()))
            before = output.read_bytes()
            failed = subprocess.run([sys.executable, str(SCRIPT), "https://other.test/"],
                                    env=environment, capture_output=True, text=True)
            self.assertNotEqual(failed.returncode, 0)
            self.assertEqual(output.read_bytes(), before)


if __name__ == "__main__":
    unittest.main()
