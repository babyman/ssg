# Changelog

## Unreleased

- Parse optional TOML frontmatter with BOM/CRLF handling, original body locations,
  source-aware failures, validated page metadata, and protected generated fields.
- Add typed source documents/pages/site models, custom page metadata, root-hosted
  canonical URL values, and escaped page titles/descriptions.
- Add --drafts/build.drafts, draft cleanup, hidden-page navigation rules, and
  deterministic flat navigation ordering by order, title, and source.
- Extend the configured example with frontmatter, a hidden page, and a draft;
  add a content guide and regression tests for parsing and publication behavior.

- Extend the Slug development log with library suggestions, suspected defects,
  evidence, workarounds, and verification status.

- Add optional site.toml with typed configuration, preserved site metadata,
  source-aware errors, strict validation, and warnings for ignored unknown keys.
- Add --config/--output/--strict/--no-strict overrides and optional .html routes.
- Validate custom input/output/staging paths, prune generated paths during root
  discovery, and preserve ownership and previous-output guarantees.
- Add a configured example, configuration guide, and focused configuration/CLI tests.

- Add a milestone implementation checklist with verified progress, dependencies,
  acceptance checks, and the next configuration/content-model tasks.

- Add an ongoing Slug development friction log with initial issues and resolutions.

- Start the Slug Site Generator with a reusable load/discover/plan/write/build API.
- Add build and check commands, recursive Markdown discovery, clean routes, safe Markdown rendering, built-in Mustache presentation, and global asset copying.
- Validate output collisions and filesystem paths; stage publication and require an ownership marker before replacing previous output.
- Add Slug tests, runnable examples, and a library capability audit.
