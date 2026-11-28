"""Package and install this checkout's reference theme into a local SSG project."""
import argparse
import json
import os
from pathlib import Path
import runpy
import shutil
import subprocess
import sys
import tempfile

REPO = Path(__file__).resolve().parents[1]
helpers = runpy.run_path(str(REPO / "scripts/verify-website.py"))
VerificationError = helpers["VerificationError"]
snapshot = helpers["snapshot"]


def installed_state(target, receipt):
    """Refuse to replace an unowned or locally edited installation."""
    if target.is_symlink() or receipt.is_symlink():
        raise VerificationError("Theme installation and receipt must not be symlinks")
    if not target.exists() and not receipt.exists():
        return
    if not target.is_dir() or not receipt.is_file() or receipt.stat().st_nlink != 1:
        raise VerificationError("Theme installation is incomplete or unowned; preserve it for manual review")
    try:
        previous = json.loads(receipt.read_text())
    except (ValueError, OSError) as error:
        raise VerificationError("Cannot read theme installation receipt") from error
    if previous != {"format": 1, "files": snapshot(target)}:
        raise VerificationError("Installed theme has local changes; move overrides into project templates/assets/data before preparing again")


def prepare(runner, project, source=REPO / "themes/slug-docs"):
    # This helper manages only this fixed reference-theme location. Resolution,
    # validation and bundle extraction remain in the Slug implementation.
    project = Path(project).absolute()
    source = Path(source).absolute()
    if project.is_symlink() or not project.is_dir():
        raise VerificationError("Project must be an existing regular directory")
    directory = project / "themes"
    if directory.is_symlink():
        raise VerificationError("Project themes directory must not be a symlink")
    target = directory / "slug-docs"
    receipt = directory / ".slug-docs-install.json"
    installed_state(target, receipt)
    directory.mkdir(exist_ok=True)
    cli = [str(runner), str(REPO / "src/main.slug"), "theme"]
    with tempfile.TemporaryDirectory(prefix=".ssg-install-", dir=directory) as temporary:
        work = Path(temporary)
        bundle = work / "slug-docs.ssg-theme"
        staged = work / "installed"
        for args in [["pack", source, bundle], ["unpack", bundle, staged]]:
            subprocess.run(cli + list(map(str, args)), cwd=REPO, check=True)
        state = {"format": 1, "files": snapshot(staged)}
        next_receipt = work / "receipt.json"
        next_receipt.write_text(json.dumps(state, sort_keys=True) + "\n")
        # Recheck before publication, including edits made while packaging.
        installed_state(target, receipt)
        backup = work / "previous"
        if target.exists():
            target.rename(backup)
        try:
            staged.rename(target)
            os.replace(next_receipt, receipt)
        except BaseException:
            if target.exists():
                shutil.rmtree(target)
            if backup.exists():
                backup.rename(target)
            raise
    print(f"Prepared {target}; edit the source theme or project overrides, then prepare again.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", type=Path, default=REPO / "website")
    parser.add_argument("--runtime-layout", choices=["checkout", "release"], default="checkout")
    args = parser.parse_args()
    try:
        runner = helpers["resolve_runner"](os.environ.get("SLUG_HOME", ""), args.runtime_layout)
        prepare(runner, args.project)
    except (VerificationError, OSError, subprocess.CalledProcessError) as error:
        print(f"Theme preparation failed: {error}", file=sys.stderr)
        sys.exit(1)
