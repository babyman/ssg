# Field Notes: an unrelated theme consumer

This example uses the reference docs theme without website branding, product
metadata, a homepage layout, custom assets, or custom template data. It is the
portability fixture for the theme's generic defaults.

From the repository root, with the configured existing Slug installation:

```sh
"$SLUG_HOME/target/release/slug" scripts/prepare-reference-theme.slug --project examples/themed
"$SLUG_HOME/target/release/slug" src/main.slug check --project examples/themed
"$SLUG_HOME/target/release/slug" src/main.slug build --project examples/themed
"$SLUG_HOME/target/release/slug" src/main.slug build --project examples/themed --config site-subpath.toml
```

The installed `themes/slug-docs` copy and `dist` are generated and ignored.
Preparation packages/unpacks the reusable source from `themes/slug-docs`.
The theme/config implementation remains a draft until the installed Markdown
module compiles again and the end-to-end acceptance checks pass.
