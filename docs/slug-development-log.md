# Slug development friction log

Record difficulties encountered while implementing this project in Slug.
Include the smallest useful example or diagnostic, the practical impact,
the resolution, and any remaining library requirement. Distinguish mistakes
in application code from library gaps and platform behavior. Add future
entries as issues arise, including resolved issues.

## 2026-11-25 — Initial generator (milestones 0–1)

Environment: existing `$SLUG_HOME/target/release/slug`, reporting
`slug-vm 0.1.0 (full build)`. Inspected source checkout:
`8b2cbd83991b4e718050dedd0cdf91570890f410`.
This identifies inspected sources, not necessarily the binary's build revision.

### TOML values require narrowing before nested access

**Encountered:** The first test attempted
`toml.parse("[site]\ntitle = 'Test'").site.title`.
Compilation failed with `operator [] does not accept Toml|nil and str`.

**Cause and impact:** A parsed table's values have the recursive `Toml`
union type, and a key lookup can return nil. Knowing the input string's
shape does not narrow that result automatically. This was a caller error,
not evidence of a runtime defect.

**Resolution:** For the parser contract test, compare the complete parsed
structure with `{site: {title: "Test"}}`. Production configuration code will
need explicit shape/type validation before using nested properties.

### Text search API was assumed instead of verified

**Encountered:** Initial test assertions referred to `slug.string.find`.
Source inspection showed that it is not an exported API; this was corrected
before those assertions were successfully compiled and run.

**Cause and impact:** Familiar convenience names are easy to assume, and
a private `findRaw` declaration is not a public text-search function.

**Resolution:** A small test helper converts both strings with
`slug.string.toBytes` and calls the verified `slug.bytes.find` export.
Its result is a byte offset; these tests only check whether a match exists.
Verify exports before writing calls.

### Temporary directories can contain symbolic-link ancestors on macOS

**Encountered:** Five filesystem tests failed with
`symbolic links are not supported: /var`. The filesystem library returned
temporary paths under `/var/folders`; macOS uses a conventional `/var`
symbolic link. The generator deliberately rejects symbolic-link ancestors.

**Resolution:** A test run with `TMPDIR=/private/tmp` confirmed the cause.
The test-only `temporaryProject` helper now uses the `/private/var/...`
spelling when the expected macOS paths exist. The ordinary documented test
command passes without an environment override. Application input checks
still reject symlinks.

**Remaining requirement:** A public canonical-path API would avoid a
platform-specific spelling in tests. Canonicalization alone would not
provide protection against concurrent hostile filesystem changes.

### Markdown has no public document transformation contract

**Found during audit, not a runtime failure:** The public Markdown module
exports `toHtml`. Internal block/inline parser helpers exist, but there is
no verified public full-document parse/transform/render API.

**Impact:** Source-relative link rewriting, link validation, heading IDs,
tables of contents, and code-block transformations need a stable document
representation. Implementing these against internal details would couple
the generator to the parser.

**Current decision:** Use safe rendering for milestone 1 and leave authored
links unchanged. Record the public document API requirement for milestone 4;
do not rewrite rendered HTML with regular expressions.

### TOML syntax in the brief exceeds the installed parser's subset

**Found during audit and confirmed by a contract test:** The brief uses
`[[menus.main]]` and `[[platforms]]`. The installed TOML parser rejects
arrays of tables with a `toml.parse` error.

**Impact:** Those configuration/data examples cannot be consumed as written.
The parser also documents unsupported floats, dates/times, multiline strings,
and nondecimal integers.

**Current decision:** Configuration remains a later milestone. Before adding
menus/data, either obtain the needed upstream TOML support or document an
explicit alternative using supported arrays and inline tables. No parser or
runtime changes were made.

### Mustache needs additional validation for future custom templates

**Found during audit, not an encountered build failure:** Missing partials
render as empty text, and the public rendering API has no recursion-depth
option.

**Impact:** That behavior does not supply the brief's required diagnostics
for missing partials or bounded recursive expansion.

**Current decision:** The built-in template uses no partials. Milestone 3
must supply validation and recursion bounds before accepting custom partials.

## Verification after resolving initial implementation issues

All 15 Slug tests passed, including parser/rendering contracts, deterministic
rebuilds, binary assets, route collisions, and preservation of previous output
after validation or rendering errors:

```sh
"$SLUG_HOME/target/release/slug" tests/all.slug
```

Both example sites also built repeatedly with identical file hashes. CLI
checks verified argument failure exit codes and rejection of project, asset,
and output symlinks. See [the capability audit](library-capabilities.md) for
the broader inventory and current limitations.
