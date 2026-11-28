+++
title = "CLI"
description = "Commands and options for the existing Slug runner."
order = 20
+++

# Command line

Run the entrypoint from the SSG checkout with the configured release executable:

```sh
"$SLUG_HOME/target/release/slug" src/main.slug <build|check> [options]
```

## Commands

`check` loads and plans the complete project without publishing output. `build` performs the same validation, stages files, and replaces an owned output directory. `--help` prints usage.

## Options

| Option | Meaning |
|---|---|
| --project directory | Project root; defaults to the working directory |
| --config file | Project-relative TOML file; defaults to site.toml |
| --output directory | Project-relative output override |
| --drafts | Include draft HTML for this build |
| --strict | Reject unknown generator properties |
| --no-strict | Warn about unknown properties |
| --help | Show usage |

Values use separate arguments, not `--name=value`. Duplicate options and conflicting strict flags fail. Invalid input produces a nonzero runner exit with source diagnostics where available.

## Useful checks

```sh
"$SLUG_HOME/target/release/slug" src/main.slug check --project website
"$SLUG_HOME/target/release/slug" src/main.slug check --project website --config site-preview.toml
"$SLUG_HOME/target/release/slug" src/main.slug build --project my-site --drafts
```

Draft inclusion does not add drafts to search or sitemap indexes. There is no native serve, watch, init, or clean command yet. Use a separate static server for local viewing, as shown in the [tutorial](../getting-started/first-site.md#view-it-locally).
