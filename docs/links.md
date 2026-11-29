# Markdown links

Links to lowercase .md sources are resolved relative to the containing source
file, then rewritten through the complete published-page registry:

```markdown
[Guide](guide/index.md)
[Home](../index.md)
[Next](./next.md?view=full#examples)
```

A link from guide/start.md to ../index.md becomes /. A link to next.md follows
that page's explicit URL override or the selected clean/.html route mode.
Queries and fragments retain their exact decoded Markdown spelling; normal HTML
escaping still applies. Hidden pages can be linked. Excluded drafts cannot be
linked unless drafts are included. Missing targets fail even in non-strict mode.
No filename inference is done: guide and guide/ are not shorthand for
guide/index.md. Use an explicit Markdown source or a generated root path.

## Classification and path rules

- Source-relative .md links are normalized lexically against the source parent.
  Dot and parent components are allowed while the result stays within the
  merged logical content root, including selected [content mounts](mounts.md).
  Links can cross between a local landing page and mounted chapters. A target need not have a physical intermediate
  directory for a lexically removed component.
- Root-relative paths such as /guide/ or /assets/logo.png must exactly match
  a published page, global/local asset, or built-in resource. Alias reservations do
  not count because redirect pages are not generated. Root paths refer to
  generated URLs, so /guide/index.md is not a source reference.
- Empty, query-only, and fragment-only destinations are preserved. Nonempty
  page fragments are [validated against heading IDs](headings.md) when enabled.
- URI schemes and network-path URLs are preserved for the Markdown renderer's
  existing safety policy. Unsafe schemes such as javascript are filtered by
  that renderer. External destinations are never requested or checked for
  availability. This increment does not introduce a general URL parser.
- Other relative paths, including images and downloads, publish eligible
  content-local files at their content-relative output paths. See [assets](assets.md).
  Images pointing at relative .md sources are rejected rather than copying
  document source files as images.

Local path components retain the current ASCII policy: letters, digits, dots,
hyphens, underscores, and slash separators. Percent-encoded paths, Unicode,
spaces, backslashes, and colons in local path components are rejected. Query
and fragment suffixes are preserved without local-path validation. Page fragments
are percent-decoded once for heading lookup, without rewriting their URL spelling.
Do not use encoded paths as an alternative to the unsupported filename forms.

Direct, reference, and autolinks use the public parsed tree. Links inside
formatting, quotes, lists, and tables are visited; code spans/blocks and escaped
raw HTML remain inert. Reference diagnostics point to the link occurrence,
not its definition. Unresolved reference syntax stays ordinary text according
to the parser's contract, so it is not a link target to validate.

## Stages, API, and diagnostics

site.plan validates page/global destinations and output ownership, loads data,
and prepares selected template dependencies. It parses included pages to collect
referenced local assets and prepares all heading indexes. It validates the
complete registry, resolves menus, then rewrites and validates every page’s
fragments before rendering templates or publishing output. Failures leave
previous output intact; check never publishes or creates output parents.
Rewritten trees are local to each plan and do not mutate Page.markdown.

links.classify(url) returns kind/path/suffix. links.rewrite(document, page,
registry) returns a new public Markdown Document. links.assets(document, page,
contentRoot, discoveredFiles) inventories referenced eligible local files as
registry.Asset records. render.context/page accept
an optional final parsed Document for prepared builds; standalone calls without
that document retain plain parse/render behavior. Use site.plan for complete
registry-aware validation.

Errors have type ssg.link and source/url/line/column/span data. Line numbers
include the frontmatter offset; columns and stored spans follow the Markdown
Unicode-scalar contract. The stored span itself is relative to the body.

| Code | Meaning |
|---|---|
| SSG-LINK-001 | Unsupported local path characters or traversal outside content. |
| SSG-LINK-002 | Missing/excluded document or unpublished generated path. |
| SSG-LINK-003 | Missing/excluded/reserved local asset or invalid asset type. |
| SSG-LINK-004 | Referenced local asset exceeds the 8 MiB limit. |
| SSG-LINK-005 | Missing or invalid page-heading fragment. |

Markdown syntax/tree/limit errors retain the library's existing diagnostics.
Links written directly in Mustache layouts or metadata are outside this
Markdown transformation; named menu validation has its own contract.


With a [deployment prefix](deployment.md), authored root-relative URLs stay
logical and are validated against logical registry keys before prefixing.
Source-relative pages/assets receive the same prefix. Already deployed URLs
are not detected or stripped. Same-page/query-only fragments, absolute URLs,
and network-path references retain their behavior. Fragment validation runs
against the rewritten deployed page URLs.
