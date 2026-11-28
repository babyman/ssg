# Website verification and Pages proof of concept

The hosted workflow uses the complete [Slug v0.5.0 release](https://github.com/sluglang/slug-rs/releases/tag/v0.5.0).
It downloads the Linux archive, verifies its pinned SHA-256, and unpacks the runner,
modules, and native libraries together. No Rust build or native staging is needed.
The existing local installation remains unchanged.

## Local verification

```sh
python3 scripts/verify-website.py
```

This requires the existing full Slug installation, absolute SLUG_HOME, Node, and
Python 3 without optimization. It invokes only $SLUG_HOME/target/release/slug;
there are no local downloads, runtime builds, staging, or PATH fallbacks.
The gate runs Slug/client/Pages-target tests, checks deterministic root/subpath
artifacts and expected link failures, then rebuilds website/dist for the proposed
ssg.sluglang.org canonical root. Run one verifier/build writer at a time.

To review the project-URL proof of concept afterward:

```sh
"$SLUG_HOME/target/release/slug" src/main.slug check --project website --config site-github.toml
"$SLUG_HOME/target/release/slug" src/main.slug build --project website --config site-github.toml
python3 tests/check-website.py website/dist --base-path /ssg --canonical https://babyman.github.io/ssg/
```

## Hosted workflow

client.yml runs browser tests on pushes and PRs. website.yml is manual,
master-only, and defaults deploy to false. It no longer requires a self-hosted
runner or repository SLUG_HOME variable.

The build job uses ubuntu-24.04 and Node 22. It downloads
slug-0.5.0-linux-x86_64.tar.gz from the versioned official release URL and verifies
SHA-256 2feef61d9e72282ce0bf37b67b2ca6d6c05e582b5dd8c1f8a8426aa17938b476
before extraction. This value matches both release asset metadata and SHA256SUMS.
The full archive includes the core/filesystem/TCP native libraries and the
Markdown/Mustache modules. Its layout is bin/slug, lib/, and clutch/.

The verifier explicitly selects --runtime-layout release for this installation.
Without that flag, local verification still requires target/release/slug. Neither
mode falls back to PATH or the other layout; archive files are never copied into
a fake checkout layout. Publishing does not require a native watch session;
native watch remains macOS-only.

For deploy=false, the final review artifact targets https://babyman.github.io/ssg/
without accessing Pages settings. For deploy=true, configure-pages reads the
existing settings and scripts/pages-target.py selects a known mount:

| Pages metadata | Authored config | Public prefix |
| --- | --- | --- |
| babyman.github.io/ssg/ | site-github.toml | /ssg |
| ssg.sluglang.org/ | site.toml | root |

Canonical URLs use HTTPS. Unexpected hosts, prefixes, credentials, queries, or
fragments fail before upload. The selected config builds/checks website/dist;
verified-website contains only that artifact, including its ownership marker.
A Slug regression guards the GitHub config against drifting from production
except its mount.

With deploy=true, a separate Linux job downloads this run's verified artifact
with digest mismatch set to error, rechecks links/canonicals for the selected
mount, and packages it for Pages. Only the final deploy job receives Pages-write
and OIDC permissions. It uses the github-pages environment and depends on
successful packaging. Website runs are serialized; direct actions are SHA-pinned.
See [GitHub's Pages workflow contract](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages).

## Activation

Read-only metadata on 2026-11-28 reports babyman/ssg public, default branch master,
and has_pages=false. This task made no visibility change. The connected GitHub
app does not expose Pages setup/dispatch. GitHub CLI authentication is now
available; if setting this up on another machine, authenticate interactively
in its terminal rather than pasting tokens into chat:

```sh
gh auth login --scopes workflow
```

1. Commit/push the reviewed source and workflow to master, including the pending
   search navigation fix. Generated dist stays ignored.
2. Run verification, wait for completion, and inspect the uploaded artifact:

   ```sh
   gh workflow run website.yml --repo babyman/ssg --ref master -f deploy=false
   gh run list --repo babyman/ssg --workflow website.yml
   gh run view RUN_ID --repo babyman/ssg
   gh run download RUN_ID --repo babyman/ssg -n verified-website --dir /path/to/review
   ```

3. Set Settings → Pages → Build and deployment → Source to GitHub Actions.
   Keep the default project URL for this POC. Review github-pages environment rules.
4. Publish the reviewed source:

   ```sh
   gh workflow run website.yml --repo babyman/ssg --ref master -f deploy=true
   ```

5. Wait for deployment success and check its live URL, navigation, search,
   resources, and sitemap. A passing local build does not prove a hosted run.

Commands follow the official [workflow dispatch CLI](https://cli.github.com/manual/gh_workflow_run).
Local checks pass. The first Linux release verification, GitHub workflow, Pages
activation, and live publication remain to be executed. actionlint is not installed;
YAML and workflow guards were checked without installing it.

## Later domain and release upgrades

Configure ssg.sluglang.org and its certificate/DNS using [hosting setup](github-pages.md),
then rerun deploy=true. Metadata selects the root config without rewriting source.
For future Slug upgrades, update the versioned archive URL, installation directory,
and pinned SHA-256 together, then run deploy=false before publishing.
