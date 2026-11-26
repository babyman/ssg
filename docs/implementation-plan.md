# Implementation plan

Last reviewed: 2026-11-25.

The [brief](ssg-brief.md) defines intended behavior. This checklist tracks
delivery against it; it does not make the entire brief part of the current
implementation. Checked items have implementation or recorded verification.
Unchecked items remain work, including acceptance checks.

Current position: milestone 2 is complete and milestone 3 is in progress,
with 83 passing Slug tests. Custom layouts/partials and hierarchical navigation,
breadcrumbs, and sequence links are implemented. Explicit menus and structured
data are the remaining milestone-3 feature work.

## How to maintain this plan

- Work in small changes with one observable behavior and focused tests.
- Update this checklist, README, and Unreleased changelog when behavior changes.
- Record Slug difficulties and resolutions in [the development log](slug-development-log.md).
- Verify unfamiliar APIs against installed sources; keep the
  [capability audit](library-capabilities.md) current.
- Keep new modules under src/ and introduce them when needed.
- Do not rebuild/install the runtime or stage clutches without explicit user confirmation.
- Keep unsupported options explicit: reject them rather than silently accepting them.
- A milestone is complete only when its acceptance checks pass.

## Milestone 0 — Foundation and library audit

- [x] Read the brief and application language guidance.
- [x] Establish application structure, slug.toml, README, and documented commands.
- [x] Verify the configured release runner starts.
- [x] Audit Markdown, Mustache, TOML, filesystem, string, and test APIs.
- [x] Document library gaps and current platform/resource limits.
- [x] Add the Slug test harness and contract tests.
- [x] Add the ongoing Slug development log.
- [x] Establish the project Git repository; present when configuration work began.

Acceptance evidence: the CLI executes and library contract tests pass.
The project now has its own Git repository. Create commits only when requested.

## Milestone 1 — Minimal static generator

- [x] Discover Markdown in content/ or the project-root fallback.
- [x] Exclude hidden paths and reserved project-root directories.
- [x] Render safe Markdown with the installed library.
- [x] Provide a built-in Mustache template and stylesheet.
- [x] Derive basic titles, clean routes, and output paths.
- [x] Provide deterministic basic page navigation.
- [x] Copy global assets without changing bytes.
- [x] Expose load/discover/plan/write/build stages through ssg.site.
- [x] Add build/check commands and help.
- [x] Reject conflicting output files and file/directory paths before publication.
- [x] Reject symlink paths and refuse replacement of unowned output.
- [x] Stage output, replace owned output, and remove stale generated files.
- [x] Verify validation/render failures preserve the previous output.
- [x] Verify minimal and multi-page examples, repeat-build file hashes, and CLI failure exit codes.

Acceptance evidence: 15 Slug tests passed; both examples built twice with
identical file hashes. CLI checks covered argument errors, non-writing check,
and project/asset/output symlinks. Current limits include root-hosted URLs,
POSIX paths, ASCII URL filenames, no source-relative link rewriting, and no
concurrent-build or crash-recovery guarantee.

## Milestone 2 — Configuration and content model

Deliver the smallest configured website before custom presentation.

- [x] Export and consume a typed SiteConfig contract with validated values.
- [x] Export and consume typed SourceDocument, Page, and SiteModel contracts.
- [x] Define useful typed section, route, and registry contracts.
- [x] Add site.toml loading with source-aware TOML diagnostics.
- [x] Resolve relative configured paths against the project root.
- [x] Validate input/output overlap and extend ownership checks to configurable output.
- [x] Preserve arbitrary site metadata; validate generator-owned keys and value types.
- [x] Implement strict-mode unknown-key errors and explicitly reject unavailable features.
- [x] Add CLI --config, --output, --strict, and --no-strict overrides with documented precedence.
- [x] Add --drafts once frontmatter and draft semantics are implemented.
- [x] Extract optional +++ frontmatter, including BOM and CRLF handling.
- [x] Diagnose malformed or unterminated frontmatter.
- [x] Validate recognized page fields, preserve custom metadata, and protect derived properties.
- [x] Support explicit titles/descriptions, order, tags, draft, and hidden.
- [x] Add section.toml and inherit template through site, ancestor sections, immediate section, and page.
- [x] Document replacement semantics and prevent inheritance of page-specific fields.
- [x] Distinguish logical routes, deployed URL paths, canonical URLs, and output paths for root-hosted sites.
- [x] Add the clean_urls=false mode for non-index .html routes.
- [x] Add explicit page route overrides.
- [x] Reserve aliases and detect page/alias/asset collisions in a complete route registry.
- [x] Validate the complete registry and output paths before Markdown/template rendering.
- [x] Exclude drafts by default, optionally include them, and keep hidden pages out of automatic navigation.
- [x] Replace unsupported-input errors for configuration, frontmatter, and draft inclusion.
- [x] Replace remaining unsupported-input errors as sections, overrides, and aliases become functional.

Acceptance checks:

- [x] Test configuration defaults, file/CLI precedence, site metadata, and invalid types/keys.
- [x] Test page and section defaults across every inheritance layer.
- [x] Test relative paths from a different working directory and unsafe/overlapping configured paths.
- [x] Test malformed frontmatter, BOM/CRLF, and draft/hidden combinations.
- [x] Test index routes, .html routes, overrides, aliases, and collisions before publication.
- [x] Build a configured example and verify deterministic output and failure preservation.

## Milestone 3 — Templates, navigation, and structured data

Dependencies: resolved milestone-2 model and explicit handling of TOML and
Mustache limitations.

- [ ] Decide and document how menus/data use arrays of tables: upstream support or a supported alternative.
- [x] Load named Mustache templates with built-in default fallback and errors for explicitly missing templates.
- [x] Keep template/partial resolution contained; diagnose missing partials and bound recursion.
- [x] Document the public template context and lightweight page summaries.
- [x] Expose implemented site/page/section/navigation/breadcrumb/sequence contexts with explicit empty menus/data/toc placeholders.
- [x] Build hierarchical navigation, including sections without landing pages.
- [x] Sort page/section siblings by explicit numeric order, title, and source/path with locale-independent comparisons.
- [x] Add active/ancestor/has_children flags, breadcrumbs, and previous/next within a section.
- [ ] Resolve named menus through the registry, require exactly one of page/url, and preserve declaration order.
- [ ] Load JSON/TOML data, validate nested key mapping, and reject duplicate keys.
- [x] Preserve escaped template variables and explicit unescaped page HTML.
- [x] Extend the documentation example with distinct home/documentation layouts and partials.
- [ ] Extend examples with explicit menus and structured data.

Acceptance checks:

- [x] Test inheritance-driven template selection, missing templates/partials, recursion bounds, and traversal.
- [x] Test ordering, hidden/draft pages, section-only nodes, breadcrumbs, sequences, and hierarchy updates.
- [ ] Test invalid menu references once explicit menus are implemented.
- [ ] Test JSON/TOML values, nested data keys, and duplicate-key diagnostics.
- [x] Verify generated navigation and custom layouts update when content changes.

## Milestone 4 — Documentation functionality

Dependency gate: verify a stable Markdown document parse/transform/render
contract before building link rewriting against parser internals. Any upstream
library implementation requires separate scope and the existing runtime rules.

- [ ] Specify the required public Markdown document API and establish an available implementation.
- [ ] Classify document, asset, fragment, site-relative, external, and other URI links on parsed structures.
- [ ] Resolve source-relative document links through the registry, preserving query/fragment components.
- [ ] Validate missing documents/assets without making network requests.
- [ ] Publish referenced local assets at content-relative paths and include them in collision checks.
- [ ] Define and test URL component encoding and Unicode filename behavior before relaxing ASCII limits.
- [ ] Specify heading normalization, Unicode handling, and duplicate-ID disambiguation.
- [ ] Add deterministic heading anchors, fragment validation, and nested tables of contents.
- [ ] Extract plain text and fenced code blocks through verified public APIs.
- [ ] Evaluate compiler lexer reuse versus a pure Slug syntax highlighter.
- [ ] Highlight Slug examples; safely escape unknown-language code.
- [ ] Keep raw HTML disabled by default; only expose an enable option if the renderer supports an explicit trust contract.

Acceptance checks:

- [ ] Repository-relative Markdown links resolve to the correct generated pages.
- [ ] Broken documents/assets/fragments fail with source-aware diagnostics.
- [ ] Duplicate and Unicode headings have specified, deterministic identifiers.
- [ ] Local assets cannot escape input/output roots or collide with pages/aliases.
- [ ] Test unsafe schemes, encoded URL forms, escaped HTML, and code that must never execute.

## Milestone 5 — Production Slug website

- [ ] Establish the website's source content and presentation in the intended location.
- [ ] Build the homepage, getting-started material, introductory tutorial, and language guide.
- [ ] Complete deployment base-path handling across links, navigation, templates, and assets.
- [ ] Generate search JSON from extracted text and add browser-side search presentation.
- [ ] Generate sitemap.xml using a validated canonical site URL.
- [ ] Exclude drafts and redirect aliases from the appropriate generated indexes.
- [ ] Decide whether to implement alias redirect pages; alias collision protection is required regardless.
- [ ] Add CI checks using the configured/approved Slug runtime and required libraries.
- [ ] Document deployment, supported runtime requirements, and reproducible build steps.

Acceptance checks:

- [ ] Generate the website entirely through SSG without external Markdown/template processors.
- [ ] Test both domain-root and subpath deployments, including canonical URLs and assets.
- [ ] Verify search and sitemap contents, deterministic output, and absence of invented build timestamps.
- [ ] Verify CI fails on invalid documentation.
- [ ] Review a concrete deployment artifact before any requested publication.

## Milestone 6 — Developer experience

- [ ] Audit installed HTTP and filesystem-watch capabilities before choosing implementations.
- [ ] Add local preview serving generated output, bound to loopback by default.
- [ ] Prevent preview access outside generated output.
- [ ] Add watch support with output exclusions, debounce, and serialized rebuilds.
- [ ] Keep the last successful site after rebuild errors and shut down cleanly.
- [ ] Add consistent structured diagnostics with codes, source locations, related sources, and suggestions.
- [ ] Support text/JSON diagnostic formatting and useful build summaries.
- [ ] Add init without overwriting existing user files.
- [ ] Add clean restricted to verified generator-owned output.
- [ ] Document interrupted-publication recovery and improve it where supported.

Acceptance checks:

- [ ] Exercise edit/rebuild/failure/recovery and shutdown in a real preview session.
- [ ] Test burst events, generated-file events, cancellation, and prevention of overlapping builds.
- [ ] Verify clean refuses unowned output and preview cannot expose the project root.
- [ ] Validate CLI exit statuses and machine-readable diagnostics for representative failures.

## Milestone 7 — Programmable documentation

The initial stage API exists; stable extension contracts and executable
documentation remain future work.

- [ ] Refine/version public stage contracts without hiding validation inside an opaque build function.
- [ ] Accept explicitly generated pages/data through standard model and validation stages.
- [ ] Define invalidation/recomputation requirements for custom transformations.
- [ ] Provide an explicitly invoked Slug build-script example.
- [ ] Define compile-only, executable, expected-output, and expected-error documentation examples.
- [ ] Verify capability isolation and resource limits before enabling executable examples.
- [ ] Add opt-in executable-documentation validation with source-linked failures.
- [ ] Generate library-reference content from verified module metadata.

Acceptance checks:

- [ ] Synthetic and authored pages share routing, navigation, and collision behavior.
- [ ] Explicit custom builds work while ordinary builds never discover/execute scripts or content code.
- [ ] Executable examples respect resource limits and cannot inherit unrestricted host capabilities.

## Milestone 8 — Performance

Dependency: a correct sequential build and representative production content.

- [ ] Measure sequential build time, memory, and stage costs on representative fixtures.
- [ ] Address measured bottlenecks and aggregate resource limits first.
- [ ] Add bounded parallel rendering only where verified Slug transfer/resource rules permit it.
- [ ] Track content/template/data/navigation/asset/config/version dependencies.
- [ ] Add content hashes, cache invalidation, and incremental rebuilds.
- [ ] Retain the sequential full build as the correctness reference.

Acceptance checks:

- [ ] Record repeatable before/after measurements that justify added complexity.
- [ ] Verify byte-identical sequential/parallel and full/incremental output.
- [ ] Verify bounded concurrency, memory behavior, cancellation, and cache invalidation.

## Next implementation session

Custom templates/partials and hierarchical navigation are complete for this
increment. All 83 Slug tests and CLI/HTML fixtures pass. The documentation
example uses home/documentation layouts, nested shared partials, breadcrumbs,
section listings, and previous/next links. Dependency graphs reject cycles;
complete menu HTML is available through navigation_html.

Finish milestone 3 in small changes:

1. Decide the explicit TOML menu/data representation against the installed parser's arrays-of-tables limitation.
2. Add named menus with exactly-one page/url validation, route-registry lookup, and declaration-order preservation.
3. Load JSON/TOML structured data, define nested key mapping, and reject duplicate keys.
4. Populate menus/data contexts, extend examples, and test missing/malformed references and values.
5. Complete the remaining milestone-3 acceptance checks before moving to Markdown document transforms.

Keep registry-before-render validation, contained source loading, deterministic
output, failure preservation, and non-writing check guarantees. Continue logging
Slug struggles, library suggestions, and observed/suspected defects.

## Verification commands

Run focused tests for changed behavior, followed by the application suite:

```sh
"$SLUG_HOME/target/release/slug" tests/all.slug
"$SLUG_HOME/target/release/slug" src/main.slug check --project examples/minimal
"$SLUG_HOME/target/release/slug" src/main.slug check --project examples/documentation
"$SLUG_HOME/target/release/slug" src/main.slug check --project examples/configured
"$SLUG_HOME/target/release/slug" src/main.slug build --project examples/minimal
"$SLUG_HOME/target/release/slug" src/main.slug build --project examples/documentation
"$SLUG_HOME/target/release/slug" src/main.slug build --project examples/configured
```

For build changes, compare repeated output and verify failed builds preserve
the previous successful site. Report exact commands and checks that could not
run. Documentation-only plan updates do not require rerunning application tests.
