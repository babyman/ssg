# Heading anchors and tables of contents

Heading IDs are enabled by default. Markdown headings at every level, including
setext headings and headings inside quotes/lists, receive deterministic unique
IDs. Inline code, fenced code, and escaped raw HTML do not create headings.
Page title metadata does not change the IDs derived from Markdown heading text.

```toml
[markdown]
heading_ids = true
```

SiteConfig.headingIds stores this validated boolean; custom configuration record
builders must supply it. site.load handles the standard configuration path.

Set false to disable generated IDs, TOCs, and heading-fragment checks for both
Markdown and menus. Document/asset target validation still runs. Existing builds
now emit heading id attributes and a TOC in the built-in layout; custom layouts
can render or omit TOCs independently while keeping anchors enabled.

## ID policy

1. Extract decoded plain text from heading children using the public tree. This
   includes code text, link labels, and image descriptions, without markup syntax.
2. Lowercase ASCII A–Z. Preserve other Unicode scalars unchanged; there is no
   transliteration, Unicode normalization, or Unicode case folding.
3. Keep ASCII letters, digits, and underscores. Replace runs of other ASCII
   characters, controls, and the Unicode whitespace below with one hyphen between
   retained characters. Remove leading/trailing separators. Preserve other
   non-ASCII scalars, including punctuation, emoji, and combining marks.
4. Use heading when the result is empty.
5. In document order, choose the first unused ID: the base, base-2, base-3, etc.
   Check against every previously assigned ID, including naturally suffixed names.

Whitespace/control separators are U+0000–0020, U+007F–00A0, U+1680,
U+2000–200A, U+2028, U+2029, U+202F, U+205F, and U+3000. This is an explicit
scalar policy, not a claim to implement every Unicode character category.

| Heading text | ID |
|---|---|
| Getting started! | getting-started |
| Installation (first) | installation-first |
| Café | café |
| ÉTÉ | ÉtÉ |
| 中文 | 中文 |
| !!! | heading |

Repeated Installation headings become installation, installation-2, etc. If
A-2 appears first, followed by three A headings, IDs are a-2, a, a-3, a-4.
Canonically equivalent Unicode spellings remain distinct: a precomposed é and
e followed by a combining accent are not normalized into one ID. Changing or
reordering headings can change their IDs; no explicit-ID Markdown extension is
introduced. Prepared custom trees are assigned the same text-derived IDs.

## TOC context

Every template receives toc, has_toc, and toc_html. toc is an ordered tree of
entries with title, level (1–6), id, url, and children. All heading levels,
including H1, are included. An entry belongs to the nearest preceding heading
with a lower level; skipped levels add no invented headings. Siblings and roots
retain document order. Empty documents/headings-disabled pages have an empty
tree and false has_toc.

```mustache
{{#has_toc}}
<aside aria-label="On this page">{{{toc_html}}}</aside>
{{/has_toc}}
```

TOC URLs are fragment URLs with non-ASCII scalars encoded as UTF-8 percent bytes.
For example, the ID café yields #caf%C3%A9. The structured title/id remain
Unicode strings. toc_html is generator-produced nested-list HTML with normally
escaped labels and URLs; only insert this generated markup unescaped. Use
ordinary escaped variables when writing your own finite-depth TOC template.
Recursive partials remain rejected by template preparation.

## Fragment validation

When IDs are enabled, all pages' heading indexes are prepared before validating
any page's links. Same-page, query-only-with-fragment, rewritten source-relative,
and generated root-page links must name an exact heading ID after decoding the
fragment's UTF-8 percent escapes once. Matching is case-sensitive and applies
no normalization. Encoded and literal Unicode fragments can both match. Plus
signs are literal plus signs, and a question mark after # belongs to the fragment.
Malformed percent escapes, invalid UTF-8, and missing IDs fail.

An absent or empty fragment is valid (the document top). Asset fragments such
as SVG view identifiers and external URLs keep their own semantics and are not
validated as page headings. Named-menu page URL fragments use the same rules.
Fragments targeting IDs supplied only by Mustache templates or raw HTML cannot
be validated against the Markdown heading index. Unresolved reference syntax
is ordinary parser text and is not a link to validate. Browser text-fragment
directives and explicit custom anchors are not implemented.

Markdown failures use ssg.link / SSG-LINK-005 with source/url/line/column/span;
line numbers include frontmatter and reference links point at their occurrence.
Menus use ssg.menu / SSG-MENU-003 with configuration source and one-based entry
property. Failed validation preserves previous output and check never publishes.

## Library stages

headings.prepare(document, enabled=true) returns Prepared {document, toc, ids}
without mutating input or dropping source spans. headings.identifier and
headings.url implement the documented ID and URL rules; headings.html renders
a TOC. headings.valid(destination, currentUrl, catalog) checks only page fragments;
headings.validate(document, page, catalog) adds source-aware Markdown diagnostics.
Catalog maps each included deployed page URL to its list of IDs, including empty
lists for pages with no headings. site.plan exposes this as plan.headings.

render.context/page accept an optional final Prepared outline after the prepared
Markdown Document. Standalone rendering prepares anchors/TOC by default; supply
headings.prepare(document, false) to disable them. Use site.plan to perform the
complete registry-aware link and cross-page fragment validation. Existing
Markdown byte/depth/node/output limits apply to transformed trees as well as
source; generated IDs contribute to those tree budgets.
