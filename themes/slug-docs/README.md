# Slug Docs

A reusable documentation theme for Slug Site Generator. It has no knowledge of
the website that publishes it: no product homepage, repository URLs, installation
instructions, product data, or Slug logo. The name describes its generator, not
the subject a site must document.

## Package structure

```text
theme.toml                 # identity, format/context version, safe defaults
templates/docs.mustache    # documentation layout
templates/partials/        # header, footer, search, breadcrumbs, page sequence
assets/                    # shared CSS, generic favicon, code-copy enhancement
data/theme.toml            # generic presentation defaults
```

The docs layout is the default. It consumes the ordinary site/page/navigation/
menu/search context and supports empty menus, absent TOCs, and absent optional
notes. All asset URLs respect `site.base_path`. Search, heading IDs, and Slug
syntax highlighting are enabled by default; projects may override these settings.
Copy controls are progressive browser assets; no theme code runs during builds.

## Consume the theme

The source of truth is this directory, outside `website/`. In this repository:

```sh
python3 scripts/prepare-reference-theme.py
python3 scripts/prepare-reference-theme.py --project examples/themed
```

The preparation helper invokes the generator's `theme pack` and `theme unpack`
commands using the existing installation, then installs a generated local copy
at `<project>/themes/slug-docs`. It refuses to replace unowned or locally edited
copies. Re-run after editing this source theme; direct edits to the installed
copy are not the authoring workflow. Installation is a development step and
does not happen while the site generator loads a site. Run one writer at a time.

The package/config/init implementation is still a draft; full verification is
currently blocked by the installed Markdown module's compilation failure.

Projects select the installed copy explicitly:

```toml
[theme]
path = "themes/slug-docs"
```

Project layouts/partials and matching asset files override theme files. Project
data replaces whole top-level keys; overriding `data/theme.toml` therefore means
supplying the complete theme settings object, rather than a recursive merge.

## Presentation settings

`data/theme.toml` supplies `brand_mark`, `split_brand`, and the lists
`footer_notes`, `sidebar_notes`, `colophons`, `status_labels`, and `stylesheets`.
Empty lists omit the associated markup. The default brand uses `site.title`;
when `split_brand = true`, supply `brand_primary` and `brand_secondary` too.
Stylesheet paths are project-relative public URLs such as `assets/custom.css`.
The generic favicon can be overridden at `assets/mark.svg`.

The generator website adds its own `templates/home.mustache`, homepage data,
stylesheet, and branding. `examples/themed` is a separate Field Notes site with
no product data and no presentation overrides.

The `.ssg-theme` bundle is sorted JSON with hex file contents and SHA-256 checks.
The manifest declares format 1 and template context 1. No network resolver,
build hooks, or runtime dependency installation is part of this package.
