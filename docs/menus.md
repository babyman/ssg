# Named menus

Site configuration may define menus as ordered arrays of inline tables:

```toml
[menus]
main = [
    { label = "Home", page = "index.md" },
    { label = "Guide", page = "guide/index.md" },
    { label = "GitHub", url = "https://github.com/sluglang/slug-rs" },
]
footer = [{ label = "Contact", url = "mailto:team@example.com" }]
```

This is the supported alternative to the brief's [[menus.main]] examples.
The installed TOML parser does not support arrays of tables; SSG does not
preprocess or partially emulate that syntax. Multiline arrays, inline tables,
and comments are supported by the installed parser. Array order is menu order;
entries are not sorted by label, navigation order, or source path.

Menu names use nonempty ASCII letters, digits, hyphens, and underscores.
Each entry requires a nonblank string label and exactly one nonblank string
page or url. Unknown entry properties fail in strict mode; non-strict mode
reports warnings and ignores them. Invalid known fields and missing/unsafe
targets remain errors in either mode. Limits are 64 names and 1024 total entries.

## Page and URL targets

page is a content-relative .md source path, not a route and not relative to
the configuration file. A leading ./ is normalized; absolute paths and parent
traversal fail. The complete route registry resolves the source, so clean URL
mode and page URL overrides are respected automatically.

Hidden pages can be linked explicitly: hidden excludes automatic navigation,
not author-defined menus. A draft reference fails when the draft is excluded
and works when drafts are explicitly included. Missing source pages fail.

url may be a generated site path or an external http(s)/mailto URL:

- Site paths must exactly match a generated page, global asset, or built-in
  public resource. Queries/fragments are preserved and ignored for target/active
  lookup. Page fragments are [validated against headings](headings.md) when
  heading IDs are enabled; asset/external fragments are not checked.
- Alias-only reservations are not working redirects and cannot be URL targets.
- External links require an explicit http://, https://, or mailto: scheme,
  case-insensitively. HTTP(S) hosts use the current limited ASCII host syntax;
  internationalized hosts/user-info and general URL parsing remain unsupported.
- Network-path references, bare relative URLs, unsupported schemes, whitespace,
  controls, backslashes, and unsafe/traversal site paths fail. No network request
  is made to validate an external destination.

Use page rather than url for authored content whenever possible: page targets
survive route changes. An explicit /guide path does not normalize to /guide/;
url refers to the exact generated path.

## Template context

```mustache
{{#has_main_menu}}
<nav aria-label="Main menu">
{{#menus.main}}
    <a href="{{url}}"{{#active}} aria-current="page"{{/active}}>{{label}}</a>
{{/menus.main}}
</nav>
{{/has_main_menu}}
```

Each entry exposes label, url, source (the Markdown source, or empty for URL
entries), path (the lookup path, or empty for external links), external, and
active. A page target is active for that source page. A site-path target is
active for that deployed path, ignoring query/fragment. External links are
never automatically active. Menus do not acquire hierarchy ancestor flags.

has_main_menu and has_footer_menu test whether those named menus have entries.
The built-in layout renders them when nonempty. Any other name is available
to custom templates as menus.<name>. Labels/URLs use ordinary escaped variables;
empty menus are valid. An absent menu map is empty, not an enabled feature flag.

## Library API and diagnostics

menus.parse(raw, source, strict) produces typed Definitions and warnings;
config.load stores them as config.menus/config.warnings. menus.resolve accepts
definitions, registry bySource routes, the generated public paths (excluding
aliases), and the configuration source. site.plan exposes the result as
plan.menus. menus.context adds per-page active flags without mutating it.

Invalid declarations/URL syntax use ssg.menu / SSG-MENU-001. Missing or excluded
targets use SSG-MENU-002. Both retain source/property, including a one-based
entry position such as menus.main[2].page. Invalid top-level menus table shape
or TOML syntax may still report configuration errors. Menu resolution occurs
after complete registry validation, including referenced content-local assets,
and before Markdown/template rendering. Data loading and template preparation
precede local asset collection. Failed validation preserves previous output;
check never publishes files.

Missing or invalid page-heading fragments use SSG-MENU-003 with the same
configuration source and one-based URL property. Empty fragments are valid.


For [subpath deployment](deployment.md), declarations remain logical. Resolved
entry url/path values include the base prefix; path is the deployed target path
without query/fragment. This keeps active matching aligned with page.url.
menus.resolve accepts an optional final basePath for direct callers; site.plan
supplies it. External URLs remain unchanged.
