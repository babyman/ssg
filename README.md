# Slug Site Generator

A library-first static site generator written in Slug. The design and roadmap
are in [the brief](docs/ssg-brief.md). Track completed work and next steps in
[the implementation checklist](docs/implementation-plan.md).

The generator supports Markdown discovery, safe HTML, built-in Mustache
presentation and CSS, clean URLs, global assets, and validated output planning.
Configuration includes site.toml metadata/paths, strict validation, CLI overrides,
and optional .html routes. TOML frontmatter supplies page metadata, navigation
ordering, drafts, and hidden pages. See [configuration](docs/configuration.md),
[content](docs/content.md), and [the configured example](examples/configured/site.toml).

Section configuration, custom templates, source-relative link rewriting, local
assets, and preview remain later work. Requested unavailable
features produce explicit errors.

## Run

Use the existing full Slug installation with its core, filesystem, Markdown
and Mustache clutches. No Rust build or runtime installation is needed.

```sh
"$SLUG_HOME/target/release/slug" src/main.slug --help
"$SLUG_HOME/target/release/slug" src/main.slug check --project examples/minimal
"$SLUG_HOME/target/release/slug" src/main.slug build --project examples/minimal
"$SLUG_HOME/target/release/slug" src/main.slug build --project examples/documentation
"$SLUG_HOME/target/release/slug" src/main.slug build --project examples/configured
"$SLUG_HOME/target/release/slug" src/main.slug check --project examples/configured --drafts
"$SLUG_HOME/target/release/slug" tests/all.slug
```

Serve or deploy the resulting `dist/` with any static host at the domain root.
The generated site needs no Slug runtime. Paths supplied to `--project` resolve
from the working directory. Input paths and output paths use POSIX semantics.

## Content conventions

Use `content/` if present, otherwise the project directory. Only lowercase
`.md` files become pages. Hidden files/directories are excluded. In project-root
fallback mode, reserved top-level directories (including docs, src, tests, templates, assets, data and output)
are also excluded. Filenames used in URLs must contain ASCII letters, digits,
dots, hyphens or underscores. Symlinks and special files are rejected.

`index.md` becomes `dist/index.html`; `about.md` becomes
`dist/about/index.html`; `guide/index.md` becomes `dist/guide/index.html`.
Titles use frontmatter, then the first unindented `# ` heading outside fenced
code, then the filename. Flat navigation excludes hidden pages and sorts by
explicit numeric order, title, then source. Drafts are excluded unless --drafts
or build.drafts=true is set. Hierarchical navigation remains future work.

Global `assets/` files are copied under `dist/assets/`, byte for byte.
`assets/ssg.css` is reserved for built-in styling.
Use deployed links such as `/guide/`; Markdown source links and content-local
assets are not rewritten yet. The built-in presentation assumes root hosting.

Markdown is limited to 64 KiB per document; copied assets to 8 MiB each.
The complete output plan is held in memory; aggregate memory is not bounded.
Raw HTML is escaped and embedded code is displayed without execution.

## Library and output

```slug
val site = import("ssg.site")
val config = site.load("examples/minimal")
val model = site.discover(config)
val outputPlan = site.plan(model)
site.write(outputPlan)
// Or: site.build("examples/minimal")
```

`check` loads and renders the complete plan without writing output.
Conflicting files and directory paths fail before publication.
`build` stages files beside `dist`, then replaces a recognized SSG output
directory. A nonempty or empty existing `dist` without the exact
`.ssg-output` ownership marker is refused. Never add that marker to a
directory containing files you want to preserve: subsequent builds replace
the whole owned directory and remove stale files.

Interrupted publication may leave `dist.ssg-stage` or `dist.ssg-backup`.
SSG refuses another publication until those directories are inspected and
recovered manually. Run only one build per project at a time.

See [the capability audit](docs/library-capabilities.md) for verified contracts,
library gaps, platform limits and publication guarantees.
