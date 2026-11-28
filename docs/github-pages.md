# Proposed GitHub Pages hosting

The intended public address is https://ssg.sluglang.org/. website/site.toml now
generates canonical URLs and sitemap locations for that root mount. No /ssg
prefix is needed on the custom hostname. A temporary build for the default
https://babyman.github.io/ssg/ project URL would need that full URL in site.url
instead, so links receive /ssg until the custom domain is configured. This setting does not configure hosting.

## Build the artifact

From the repository root, using the existing approved installation:

```sh
"$SLUG_HOME/target/release/slug" tests/all.slug
node --test tests/search-client.test.js
"$SLUG_HOME/target/release/slug" src/main.slug check --project website
"$SLUG_HOME/target/release/slug" src/main.slug build --project website
python3 tests/check-website.py website/dist --canonical https://ssg.sluglang.org/
```

The deployment artifact is website/dist, with index.html at its root. It contains
static files and requires no Slug runtime on GitHub Pages. The prepared manual workflow uses an existing installation on a trusted runner;
see [CI setup](website-ci.md). No Slug runtime is installed on a GitHub-hosted
runner by this project. Keep generated output out of the source checkout's commits.

## Repository eligibility and setup

Checked on 2026-11-27: origin points to babyman/ssg; the repository is private,
its default branch is master, and Pages is not enabled. Account billing/plan
eligibility was not inspected.

GitHub Pages is available for public repositories on Free, and private repositories
on applicable paid plans. Retaining this private repository therefore needs an
eligible plan or a separate public publishing repository. See [GitHub eligibility
and workflows](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages).

For an Actions deployment, configure Pages to use GitHub Actions. The build job
uploads website/dist as a Pages artifact; a deployment job uses the github-pages
environment and Pages/OIDC write permissions. The workflow definitions are prepared, but the approved build runner still
needs activation; deploy defaults off. See [the official publishing
workflow](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site).

## Custom domain and DNS

Set the Pages custom domain to ssg.sluglang.org before adding the DNS record.
For the current babyman-owned repository, create this DNS record:

```text
Type:   CNAME
Name:   ssg
Target: babyman.github.io
```

The target excludes the repository path. If the publishing owner changes, use
that owner's default github.io hostname instead. After domain setup and certificate
availability, enable Enforce HTTPS. With an Actions deployment, a repository
CNAME file is ignored; the custom domain is configured in Pages settings. See
[GitHub's custom-domain instructions](https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site/managing-a-custom-domain-for-your-github-pages-site).

No DNS/Pages settings or repository visibility were changed during preparation.
No artifact was uploaded or deployed. Review the generated site before publishing.

The complete local verification gate is `python3 scripts/verify-website.py`.
See [workflow activation](website-ci.md) before enabling automated hosting.
