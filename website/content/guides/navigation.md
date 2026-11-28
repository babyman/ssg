+++
title = "Navigation and menus"
description = "Organize source sections and add intentional named menus."
order = 30
+++

# Structure follows your files.

Content directories become sections. Hierarchical navigation follows those sections and uses published pages for real links. A section without an index can remain an unlinked label when it has visible children.

## Order the hierarchy

Page and section siblings sort by numeric order first, then title and source/path. Add `order` in page frontmatter or `section.toml` to set an intentional sequence.

```toml
title = "Guides"
order = 20

[defaults]
template = "docs"
```

Only template selection inherits through sections. Page-specific metadata such as draft, URL, and tags does not inherit.

## Add a named menu

Declare arrays of inline TOML tables:

```toml
[menus]
main = [
    { label = "Home", page = "index.md" },
    { label = "Guides", page = "guides/index.md" },
]
```

Each entry needs a label and exactly one of `page` or `url`. Source page references survive route changes. URL references can target generated logical paths or supported external destinations. Order is declaration order.

The installed TOML parser does not support arrays-of-tables syntax. Use the inline-table form above.

## Render context

Templates receive `navigation`, `navigation_html`, `breadcrumbs`, `section`, `previous`, `next`, and `menus`. Previous/next links are scoped to the current source section. Navigation nodes have active/ancestor flags; named menus have exact active flags.

Use generated `navigation_html` for a complete tree. Recursive partials are rejected; structured nodes can be rendered with finite-depth markup. [Layouts and partials](presentation.md) explains the escaping boundary.
