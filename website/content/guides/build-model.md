+++
title = "The build model"
description = "Discover inputs, inspect a plan, and publish owned output."
order = 10
+++

# A build you can inspect.

The CLI is a small wrapper around importable Slug stages. Each stage has a clear job; writing files is the final one.

## Load

`site.load(project)` reads optional TOML, applies conventions and explicit overrides, and validates configuration paths.

## Discover

`site.discover(config)` reads Markdown and metadata, resolves sections and routes, and filters drafts according to the build settings.

## Plan

`site.plan(model)` validates destinations, prepares templates, resolves document and asset links, assigns heading IDs, checks fragments, and generates enabled indexes. The resulting plan contains the complete output entries.

A check runs through this stage. It creates no output directory and publishes no files.

## Write

`site.write(plan)` stages the files beside the output directory, then replaces an SSG-owned output. A directory without the exact `.ssg-output` ownership marker is refused, even if empty.

Do not add that marker to a directory containing files you want to preserve. A successful build replaces the whole owned output and removes stale files.

## Rebuild deliberately

Input or validation failures leave the previous successful output intact. Interrupted publication may leave `.ssg-stage` or `.ssg-backup` directories that need inspection before another build. Use one writer per project; concurrent builds are not supported.

See the [library reference](../reference/library.md) for the stage calls, and [project status](../reference/status.md) for the boundaries of the current guarantees.
