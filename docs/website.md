# Dogfooding the Slug Site Generator website

The project website documents **Slug Site Generator**, rather than the Slug
language itself. The original brief's language-website milestone has been
redirected to this self-hosted documentation project. Authored sources live in
[website/](../website/README.md); generated output stays in ignored website/dist.

The site has a distinct home/docs presentation and user-facing getting-started,
first-site tutorial, authoring guides, CLI/configuration/library references, and
an honest support/status page. It uses the existing SSG pipeline directly:
frontmatter, sections, named menus, custom Mustache layouts/partials, JSON/TOML
data, highlighted inert code, source-relative links, heading anchors/TOCs, static
search, and a content-local starter configuration download.

The reusable presentation source lives in themes/slug-docs, outside website/.
The website owns its product homepage template, homepage stylesheet/data, and
logo. The Slug helper `scripts/prepare-reference-theme.slug` packages and unpacks the source into
an ignored website/themes/slug-docs installation. Project overrides then flow
through the same template/data/asset resolution as any theme consumer. The
unrelated examples/themed project exercises generic defaults; end-to-end
verification remains pending the installed Markdown compilation fix.
Theme preparation itself is implemented in Slug and runs independently of
Markdown; Python remains part of the separate website verification tooling.

The shared head partial loads themes/slug-docs/assets/code-copy.js for homepage and
documentation code blocks. The progressive enhancement wraps pre/code blocks
with a hover/focus copy icon, visible touch controls, and accessible success/error
feedback. It copies code.textContent without altering highlighted spans or
whitespace, and keeps normal selection when clipboard support is unavailable.
The client requires browser Clipboard API support and a permitted secure context;
see the [Clipboard API contract](https://developer.mozilla.org/en-US/docs/Web/API/Clipboard/writeText).

No generator implementation changes were required to build it. Three ordinary
Slug regression tests now plan the real authored site, ensuring that future
source/config/template/reference changes continue to pass the public stages.
An artifact checker additionally covers links and IDs authored in layouts, which
are outside Markdown's own registry/fragment validation.

The default site config targets the proposed https://ssg.sluglang.org/ canonical
URL with sitemap enabled; DNS and hosting still need configuration.
A separate example-host /ssg configuration exercises deployed URL/sitemap behavior.
This preserves deterministic verification without claiming a production domain.
The website README documents check/build/serve/artifact verification commands,
current dependencies, and the proposed canonical URL. See [GitHub Pages setup](github-pages.md)
for the separate hosting steps.

The source and reviewable artifact now pass the
[local and hosted verification gates](website-ci.md). The Pages POC is live at
https://sluglang.github.io/ssg/. Custom-domain/DNS setup and visual review remain
separate work.

The user resumed deployment as a POC and selected the complete Slug v0.5.0 release for a
disposable GitHub-hosted runner. site-github.toml targets the default project URL;
the workflow also handles the custom-domain root. Pages is enabled with HTTPS,
and hosted verification/deployment succeeded. Native [preview](preview.md) serves the generated website on loopback,
including its example-host subpath configuration. On macOS, `--watch` adds
debounced serialized rebuilds with last-successful-snapshot preservation; browser
refresh remains manual.
