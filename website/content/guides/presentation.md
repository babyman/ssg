+++
title = "Layouts and partials"
description = "Make the presentation yours with Mustache and shared components."
order = 40
+++

# Your layout, familiar templates.

SSG supplies a built-in presentation, and custom Mustache layouts or a shared theme can replace it. This website reads its documentation theme directly from a sibling directory and keeps its own homepage and branding overrides.

## Select a shared theme

Point to a theme directory from your project's site.toml:

```toml
[theme]
path = "../themes/slug-docs"
```

The path resolves relative to the project root. Builds read the theme directly; no copy or preparation step is required. Keep project additions and overrides in `templates/`, `assets/`, and `data/`. Matching layouts, partials, and asset files take precedence over the theme. Project data replaces whole matching top-level keys.

Theme paths may refer to sibling directories; content and output paths retain their containment rules. Use an absolute project path when referring to ancestors above the working directory. Native `serve --watch` follows external theme changes as well as your project's files.

## Select a layout

Put `docs.mustache` in `templates/`, then select it:

```toml
[defaults]
template = "docs"
```

A page can override the layout in frontmatter. Sections can inherit a template through their defaults. A missing explicitly selected layout fails; only a missing `default` layout uses the built-in fallback.

## Use the context

```mustache
<title>{{page.title}} | {{site.title}}</title>
<link rel="stylesheet" href="{{site.base_path}}/assets/site.css">
<main>{{{page.html}}}</main>
{{#has_toc}}<aside>{{{toc_html}}}</aside>{{/has_toc}}
```

Ordinary variables escape text. Use explicit unescaped insertion only for generator-produced markup such as `page.html`, `toc_html`, `navigation_html`, and `search_html`.

The context also includes site metadata, section/page summaries, named menus, data, and code inspection values. `page.text` is plain text, not HTML.

## Share partials

Put `header.mustache` in `templates/partials/` and include it with `{{> header}}`. Partial paths stay contained. Missing dependencies, cyclic includes, and resource/depth limits fail before publication.

Use the boolean flags `has_toc`, `has_main_menu`, and `page.has_canonical_url` instead of testing possibly empty strings. Empty strings are truthy in the installed Mustache engine.

## Keep deployments portable

Links supplied by page/navigation/menu fields already contain the deployment prefix. For literal resource URLs in a layout, prepend `site.base_path` as shown above. SSG does not rewrite arbitrary template URLs or copied CSS dependencies.

Next, [load structured data](data.md) or [publish the result](publishing.md).
