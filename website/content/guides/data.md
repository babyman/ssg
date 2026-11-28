+++
title = "Structured data"
description = "Reuse JSON and TOML values without executing content."
order = 50
+++

# Values alongside the content.

Files in the optional `data/` directory become template values. JSON and the installed TOML subset are supported; data is loaded once per output plan.

## Map files to keys

```text
data/
  project.toml
  releases/
    current.json
```

These become `data.project` and `data.releases.current`. The final filename extension is removed, and directories add namespace components. Files own complete leaves: `item.json` conflicts with `item.toml` and with `item/child.json`.

## Use values in a template

```toml
stage = "In development"
```

```mustache
<p>{{data.project.stage}}</p>
```

Ordinary variables escape the supplied text. JSON can contain objects, arrays, scalars, or null. Values remain inert; they do not execute Slug or cause network access.

## Respect the input contract

Keys use ASCII letters, digits, hyphens, and underscores. Dotted filename stems, duplicate JSON object keys, namespace conflicts, unsupported formats, and malformed values fail explicitly. Hidden inputs are ignored; accessed symlinks are rejected.

The installed TOML subset supports strings, decimal integers, booleans, arrays, inline tables, dotted keys, and table headers. Use arrays of inline tables for records; arrays-of-tables, floats, dates, and multiline strings are not supported.

See [configuration and limits](../reference/configuration.md#current-limits) before using large catalogs.
