# Implementation plan

Last reviewed: 2026-11-25.

The [brief](ssg-brief.md) defines intended behavior. This checklist tracks
delivery against it; it does not make the entire brief part of the current
implementation. Checked items have implementation or recorded verification.
Unchecked items remain work, including acceptance checks.

Current position: the minimal generator works, with 15 passing Slug tests.
Milestone 2 is next. Later milestones remain a roadmap, not a release promise.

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
- [ ] Establish the intended Git repository boundary; the initial directory had no Git repository.

Acceptance evidence: the CLI executes and library contract tests pass.
Repository setup remains a housekeeping item; do not assume an enclosing
repository or create commits without a request.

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

- [ ] Define useful typed configuration, document, page, section, route, and registry contracts.
- [ ] Add site.toml loading with source-aware TOML diagnostics.
- [ ] Resolve relative configured paths against the project root.
- [ ] Validate input/output overlap and extend ownership checks to configurable output.
- [ ] Preserve arbitrary site metadata; validate generator-owned keys and value types.
- [ ] Implement strict-mode unknown-key errors and explicitly reject unavailable features.
- [ ] Add CLI --config, --output, --drafts, and --strict overrides with documented precedence.
- [ ] Extract optional +++ frontmatter, including BOM and CRLF handling.
- [ ] Diagnose malformed or unterminated frontmatter.
- [ ] Validate recognized page fields, preserve custom metadata, and protect derived properties.
- [ ] Support explicit titles/descriptions, order, tags, draft, and hidden.
- [ ] Add section.toml and inherit template through site, ancestor sections, immediate section, and page.
- [ ] Document replacement semantics and prevent inheritance of page-specific fields.
- [ ] Distinguish logical routes, deployed URL paths, canonical URLs, and output paths.
- [ ] Add explicit route overrides and the clean_urls=false mode.
- [ ] Reserve aliases and detect page/alias/asset collisions in a complete route registry.
- [ ] Move registry/path validation ahead of page rendering; current validation protects publication.
- [ ] Exclude drafts by default, optionally include them, and keep hidden pages out of automatic navigation.
- [ ] Replace the temporary unsupported-input errors as each feature becomes functional.

Acceptance checks:

- [ ] Fixture tests cover defaults, every precedence layer, metadata preservation, and invalid types/keys.
- [ ] Test relative paths from a different working directory and unsafe/overlapping configured paths.
- [ ] Test malformed frontmatter, BOM/CRLF, and draft/hidden combinations.
- [ ] Test index routes, .html routes, overrides, aliases, and collisions before publication.
- [ ] Build a configured example and verify deterministic output and failure preservation.

## Milestone 3 — Templates, navigation, and structured data

Dependencies: resolved milestone-2 model and explicit handling of TOML and
Mustache limitations.

- [ ] Decide and document how menus/data use arrays of tables: upstream support or a supported alternative.
- [ ] Load named Mustache templates with built-in default fallback and errors for explicitly missing templates.
- [ ] Keep template/partial resolution contained; diagnose missing partials and bound recursion.
- [ ] Document the public template context and lightweight page summaries.
- [ ] Expose site, page, section, navigation, menus, breadcrumbs, toc, previous, next, and data consistently.
- [ ] Build hierarchical navigation, including sections without landing pages.
- [ ] Sort by explicit numeric order, then title, then source with locale-independent comparisons.
- [ ] Add active/ancestor/has_children flags, breadcrumbs, and previous/next within a section.
- [ ] Resolve named menus through the registry, require exactly one of page/url, and preserve declaration order.
- [ ] Load JSON/TOML data, validate nested key mapping, and reject duplicate keys.
- [ ] Preserve escaped template variables and explicit unescaped page HTML.
- [ ] Extend the documentation example with distinct home/documentation templates, partials, menus, and data.

Acceptance checks:

- [ ] Test inheritance-driven template selection, missing templates/partials, recursion bounds, and traversal.
- [ ] Test navigation ordering ties, hidden/draft pages, section-only nodes, and invalid menu references.
- [ ] Test JSON/TOML values, nested data keys, and duplicate-key diagnostics.
- [ ] Verify generated navigation and custom layouts update when content changes.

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

Start with these milestone-2 tasks; do not begin the entire milestone at once.

1. Define configuration/page contracts and source-aware validation conventions.
2. Implement basic site.toml metadata, paths, and supported build options.
3. Test defaults, invalid configuration, CLI precedence, and output overlap.
4. Add frontmatter and draft/hidden semantics with focused fixtures.
5. Add section inheritance, explicit routes, and the pre-render registry.

Carry forward the existing deterministic-build, output-preservation, and
non-writing check guarantees with each change. Keep the existing examples
working alongside the new configured example.

## Verification commands

Run focused tests for changed behavior, followed by the application suite:

```sh
"$SLUG_HOME/target/release/slug" tests/all.slug
"$SLUG_HOME/target/release/slug" src/main.slug check --project examples/minimal
"$SLUG_HOME/target/release/slug" src/main.slug check --project examples/documentation
"$SLUG_HOME/target/release/slug" src/main.slug build --project examples/minimal
"$SLUG_HOME/target/release/slug" src/main.slug build --project examples/documentation
```

For build changes, compare repeated output and verify failed builds preserve
the previous successful site. Report exact commands and checks that could not
run. Documentation-only plan updates do not require rerunning application tests.
