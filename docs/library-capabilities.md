# Installed library audit

Audited against the configured release runner at
`$SLUG_HOME/target/release/slug`; source checkout revision
`8b2cbd83991b4e718050dedd0cdf91570890f410`.
The runner reports `slug-vm 0.1.0 (full build)`.
The copied language guide records an older baseline. Source revision alone
does not establish the binary build revision; runnable contract tests verify
the capabilities used here.

| Module | Available contract | Consequence |
|---|---|---|
| slug.text.markdown | toHtml(source, options), safe CommonMark/GFM HTML; 64 KiB default limit | Used directly; raw HTML stays escaped and unsafe schemes are refused. |
| slug.text.markdown.block / inline | Internal parsing helpers used by the renderer | No public full-document parse/transform/render contract. Need a stable document API for link inspection, rewriting, headings, code blocks, and plain text in milestone 4. Do not rewrite rendered HTML with regex. |
| slug.text.mustache | parse, render(template, data, partials); escaped ordinary variables | Used for default presentation. The library still renders missing partials empty and exposes no depth option; SSG now validates reachable dependencies, rejects cycles, and enforces preparation limits before rendering. |
| slug.fmt.toml | parse returns maps; strings, decimal integers, booleans, arrays, inline tables, dotted keys and tables | Used for site configuration and frontmatter with source-aware errors. Floats, dates, multiline strings, nondecimal integers and arrays of tables are unsupported. Menus and data use the documented arrays-of-inline-tables alternative; the brief's [[menus.main]] and [[platforms]] syntax remains unsupported. |
| slug.io.fs | openRead/openWrite, bounded read, write, close; stat/list; makeDirectory, rename, remove/removeAll, temporaryDirectory, join | Sorted discovery, link rejection, asset copying, and staged publication are possible without new native APIs. stat does not follow final links; every ancestor is inspected. No realpath/open-at containment guarantee against concurrent hostile filesystem changes. |
| slug.string / slug.std | Unicode scalar strings, UTF-8 conversion, split/join/sort, transformations and iteration | Enough for deterministic sequential builds. URL encoding and general portable path semantics remain future work. |
| slug.test / slug.test.runner | assertions, @test and @testWith discovery | Application harness returns runner status; library contracts tested alongside behavior. |

No runtime rebuilds, installations, native clutch staging, network access,
or source execution are part of a site build.

This first slice supports POSIX filesystems and ASCII URL path characters.
Links remain as authored until milestone 4; use deployed routes for now.
Only global assets are copied. Symlinks are rejected, not followed.
Concurrent builds and filesystem mutation during a build are unsupported.
Publication uses two directory renames with rollback on a failed publish;
there is a short interval between renames and no crash recovery protocol.
The previous output remains available after ordinary validation/render errors.

## Configuration increment — 2026-11-25

site.toml now uses the installed TOML API. Configuration is checked through
an exported structural SiteConfig type and explicit runtime shape validation.
Known invalid types and unavailable feature requests fail even in non-strict
mode. Metadata and nested custom site fields are preserved.

Configured paths remain POSIX/project-relative, with ancestor symlink checks,
publication/input overlap validation, and discovery exclusions. No new native
APIs or runtime changes were required. URL support remains a limited
root-hosted metadata contract; full URL parsing/encoding is still future work.
See [configuration](configuration.md) for supported fields and limitations.

## Frontmatter and page metadata increment — 2026-11-25

The same TOML parser now handles document headers. Extraction preserves the
newline before the closing delimiter so CRLF metadata remains valid TOML.
Parser line numbers are translated to document coordinates; the original
error remains available as cause. No parser extensions or runtime changes
were needed.

SourceDocument, Page, and SiteModel use exported structural record types.
Page metadata is explicitly narrowed and validated before draft filtering.
Navigation is prepared once per plan using existing collection operations
and an application-owned insertion sort. General sorting is not required
for this slice; profiling larger sites remains a later milestone.

Heading titles still use the existing simple line scan. Rich heading/plain-text
extraction, source-relative link transformation, section navigation, and full
URL handling continue to depend on the gaps recorded above.

## Sections and route registry increment — 2026-11-25

Filesystem list/stat operations are sufficient to collect both files and
empty directories in one application traversal. io.scan now exposes that
snapshot while io.walk retains its file-list API. Incidental parents of
excluded output/config/input paths are omitted from sections unless real
source content justifies them. No new native operations were needed.

Section TOML uses the same verified parser; only template is inheritable.
Explicit route parsing/normalization remains application-owned and limited
to root-hosted ASCII directory/.html routes. The complete registry validates
page, alias, asset, and built-in destinations before rendering. Output path
comparisons conservatively reject ASCII case-only conflicts across hosts.

Valid custom template names can now be inherited and overridden, but selected
custom templates still fail planning until milestone 3 adds actual loading
and rendering. The earlier Mustache missing-partial/recursion gaps still apply.
See [sections](sections.md) and [routes](routes.md) for current contracts.

## Custom templates and hierarchical navigation — 2026-11-25

Mustache parse returns a map whose mustache node list exposes partial/parent
references, section/block children, and parent block arguments in the inspected
sources. Contract tests verify that representation. SSG uses it to validate
all reachable dependencies before rendering, including inactive references,
with cycle, nesting, file/text, and dependency-visit limits. The library still
has no public bounded-render/missing-partial policy option; the application
supplies these checks. Syntax parsing precedes SSG's parsed-node depth checks.

Recursive structural aliases support the navigation Node/Tree contracts.
Record-typed values cannot gain undeclared fields through merge and cannot
be assumed to be concrete maps; explicit presentation maps avoid that boundary.
The installed record-types reference documents this behavior. No runtime or
native changes were required.

A typed source hierarchy now feeds breadcrumbs, sibling sequences, section
listings, and lightweight summaries. Built-in tree markup uses Mustache's normal
escaping and has_page booleans, because empty strings are truthy in this engine.
Custom layouts can consume either the structured tree or escaped navigation_html.
See [templates](templates.md) and [navigation](navigation.md).


## Menus and structured data — 2026-11-26

The installed TOML parser accepts ordered arrays of inline tables, including
multiline arrays. That is the explicit alternative for named menu declarations
and TOML record lists; arrays-of-tables syntax remains unsupported. No parser
preprocessing or runtime/library changes were introduced.

slug.fmt.json exports Json and parseStrict(source, options). The latter rejects
duplicate decoded object keys, including nested keys and duplicates after null,
and accepts maxDepth=64. Tests verify malformed input, escaped-key equality,
null/scalar/array roots, and offset/key diagnostics. TOML errors retain line/
column; both formats retain causes when wrapped by data loading.

Recursive aliases work for static Json/Values annotations but are documented
as unavailable for runtime type matching. Data namespace insertion matches map
and relies on the statically checked recursive value contract. Namespace owners
are tracked separately from values, so null/false/zero cannot hide conflicts.

Menu URL handling is an application-owned, limited root-hosted ASCII policy,
not a general URL parser. Generated paths resolve through the complete registry;
alias reservations are excluded because redirects are not generated. External
http(s)/mailto destinations are never requested. See [menus](menus.md) and
[data](data.md) for formats, limits, diagnostics, and public contracts.
