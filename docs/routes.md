# Routes, aliases, and the registry

Routes default to content-relative Markdown filenames. Clean URL mode produces
directories with index.html; disabling it makes non-index pages use .html.
Changing a title never changes an inferred route.

Page frontmatter can explicitly override that mapping:

```toml
url = "/language/concurrency/"
aliases = ["/old-guide/", "/tutorial.html"]
```

## Explicit route rules

| Declaration | Logical/deployed route | Output path |
|---|---|---|
| / | / | index.html |
| /guide | /guide/ | guide/index.html |
| /guide/ | /guide/ | guide/index.html |
| /guide/start.html | /guide/start.html | guide/start.html |
| /guide/index.html | /guide/index.html | guide/index.html |

These explicit rules take precedence over clean_urls. In particular, an
extensionless override gets a trailing slash even when clean_urls=false.
Explicit .html routes retain their spelling; /guide/ and /guide/index.html
are distinct public routes that conflict if assigned to different producers
because they map to the same output file.

Routes must start with exactly one slash. Current path characters are ASCII
letters, digits, slash, dot, hyphen, and underscore. Empty interior segments,
dot/parent traversal segments, query strings, fragments, percent escapes,
backslashes, network references, and external URLs are rejected. Directory
routes may contain dotted names; file routes must end in lowercase .html.
A dotted final component without .html requires a trailing slash.

page.route is the logical route, page.url the deployed path, page.output the
relative filesystem destination, and page.canonical_url the optional absolute
URL derived from site.url. Deployment is still limited to domain roots.

## Alias reservations

Aliases use the same parser and normalization rules as page overrides. They
reserve both the public route and its prospective output file. Duplicate
aliases, a page aliasing its own route/output, and aliases colliding with
other pages/assets all fail.

This implementation does not generate redirect pages or server redirect
configuration. A reserved alias is not a working link. Alias output paths are
visible in the registry but absent from the generated file entries. Redirect
generation remains a separate optional feature.

Excluded drafts reserve neither routes nor aliases. Hidden pages still reserve
their routes and aliases because they are published normally. Invalid route
syntax is a metadata error even in an excluded draft.

## Validation order and output integrity

site.plan first discovers global assets and builds the complete registry for
included pages, aliases, assets, built-in styling, and the ownership marker.
It validates routes, output containment, duplicate files, and file/directory
prefix conflicts before Markdown or template rendering. It then checks output
ownership, resolves explicit menus, loads structured data, and prepares selected
template dependencies and navigation before Markdown rendering. Template validation
follows registry validation, so a
collision cannot be hidden by a missing template or Markdown rendering error.

Output comparisons also reject ASCII case-only conflicts, so /Guide/ and
/guide/ cannot produce distinct files that would overwrite each other on a
case-insensitive filesystem. Public route spelling itself is preserved.

Collision errors identify both producing sources. Validation errors leave
the previous output untouched; check performs no publication. The staged
publication and ownership rules in [configuration](configuration.md) still
apply. Concurrent filesystem mutation and crash-safe directory exchange remain
outside the current guarantee.

## Library API and diagnostics

routes.infer(source, cleanUrls) and routes.parse(value, source, property)
return typed Route values containing route/output. registry.build(pages,
assets) returns a typed Registry; site.plan exposes it as plan.registry:

- bySource maps each included Markdown source to its Route.
- byRoute maps page, alias, asset, and built-in public paths to producer entries.
- entries records kind/source/route/output for every producer, including the
  nonpublic ownership marker.

registry.validateOutputs checks physical destinations independently and backs
the existing site.validate API. site.write validates actual file entries again.
Synthetic pages must also have consistent route/output values.

Invalid explicit routes use ssg.validation / SSG-ROUTE-001 with source/property.
Registry collisions use SSG-ROUTE-002 with source/related_source. General unsafe
output-plan paths may still use the existing unnumbered ssg.validation error.
