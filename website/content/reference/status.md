+++
title = "Project status"
description = "What works now, and the boundaries that still matter."
order = 40
+++

# In development. Built with SSG.

SSG is a static site generator written in Slug. This website uses the same source, CLI, Markdown pipeline, templates, data loading, and asset handling it documents.

## Implemented today

Markdown discovery, TOML frontmatter and sections, custom Mustache layouts/partials, hierarchical navigation, named menus, JSON/TOML data, source-relative links and local assets, heading anchors/TOCs, Slug highlighting, search, sitemaps, and root/subpath deployment URLs are implemented.

The project includes Slug contract/regression tests, browser-client interaction tests, and a loopback preview command for a fixed generated snapshot. This website is a real authored project used to exercise the public build pipeline.

## Current boundaries

- The configured full Slug installation and matching native filesystem support are required to build. Current paths are POSIX.
- Publishable filenames and URL path segments remain ASCII. Unicode heading text/fragments follow a separate policy.
- Alias paths are reserved for collision safety, but redirect pages are not generated.
- Raw Markdown HTML is escaped. Slug highlighting is a tolerant display tokenizer, not a compiler or semantic validator.
- Preview supports `--watch` with native filesystem events on macOS; other platforms require build-once preview and a restart after edits. There is no browser live reload, incremental cache, init, or clean command yet.
- Normal builds never execute documentation code. Executable examples and stronger extension contracts are future work.
- Final output and aggregate memory are not bounded by per-input limits.
- Publication assumes a single writer and a stable source tree. Concurrent hostile filesystem changes and crash-safe directory exchange are outside the guarantee.

## Use it deliberately

Validate with `check`, keep authored files outside generated output, and build with the approved runtime. Review the resulting artifact before deploying it. Hidden/draft metadata is not access control.

Start with [your first site](../getting-started/first-site.md), or consult the [configuration limits](configuration.md#current-limits) when bringing an existing documentation tree.
