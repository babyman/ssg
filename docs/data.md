# Structured data

The optional configured data directory contains JSON and TOML files. They are
parsed once per output plan and exposed to all templates under data. Missing
or empty directories produce an empty map. Files are reread for each build;
modifications/removals are reflected without restarting the process.

```text
data/
  platforms.json
  releases/
    current.toml
```

platforms.json becomes data.platforms. releases/current.toml becomes
data.releases.current. The filename's final extension is removed and each
directory becomes a namespace component. Components use nonempty ASCII
letters, digits, hyphens, and underscores; dotted filename stems are rejected
to keep Mustache dotted lookup unambiguous. Keys are case-sensitive.

Hidden entries follow the shared discovery exclusions and are ignored.
Other regular files must use lowercase .json or .toml; unsupported formats
produce explicit errors rather than silently disappearing. Accessed paths
must stay within the configured input path policy; symlinks and special files
are rejected. Data inputs are never copied as public assets automatically.

## Values and TOML support

JSON files may contain objects, arrays, strings, numbers, booleans, or null.
False, zero, empty strings, and null-valued keys remain present. JSON parsing
rejects duplicate object keys at any depth, including keys equal after escape
decoding and duplicates whose first value is null.

TOML supports the installed subset: strings, decimal integers, booleans,
arrays, inline tables, dotted keys, and table headers. Use arrays of inline
tables instead of the brief's [[platforms]] example:

```toml
platforms = [
    { name = "macOS", architecture = "ARM64", supported = true },
    { name = "Linux", architecture = "x86_64", supported = true },
]
```

This file at platforms.toml exposes its array as data.platforms.platforms.
A JSON array at platforms.json instead exposes the array as data.platforms.
No extra wrapper is added to file contents. TOML arrays of tables, floats,
dates/times, multiline strings, and nondecimal integers remain unsupported.

```mustache
{{#data.platforms}}
    {{#supported}}<p>{{name}}: {{architecture}}</p>{{/supported}}
{{/data.platforms}}
<p>Release {{data.releases.current.version}}</p>
```

Use normal escaped variables for user-supplied data. Data remains inert values;
it does not execute Slug or cause network access. Mustache treats empty strings,
empty maps, and zero as truthy, while false, null, and empty lists are falsy.

## Key collisions and limits

Files own complete namespace leaves. item.json and item.toml conflict, as do
item.json and item/child.json, even if item.json contains an object or null.
There is no automatic merge between file payloads and directory namespaces.
Namespace reservations are checked independently of parsed values, before
parsing files. Diagnostics identify both producing sources.

Limits are 64 KiB per file, 128 nonhidden files, 1 MiB total source text,
32 namespace components, and 64 levels of value containers. The JSON parser
enforces maxDepth=64; TOML depth is checked after parsing because its parser
has no depth option. These bounds do not cap the final rendered website or
replace the existing trusted-template/runtime assumptions.

## Library API and diagnostics

data.load(root) returns Values, a map whose values use the installed json.Json
union. site.plan exposes it as plan.data and passes it to render.context/page.
Page/global registry validation runs before loading data. Menu resolution follows
local asset collection and complete registry validation. All structured data is
validated before template preparation and Markdown rendering, even if a
particular template does not reference every file.

| Code | Meaning |
|---|---|
| SSG-DATA-001 | Invalid data root, filename/key component, or unsupported format. |
| SSG-DATA-002 | Parse/decoding failure with source, parser location, and original cause. |
| SSG-DATA-003 | Duplicate or file/directory-prefix namespace collision, with related_source. |
| SSG-DATA-004 | Catalog, namespace, or post-parse value-depth limit. |

JSON parser locations retain Unicode-scalar offset (and duplicate key when
available); TOML retains line/column. JSON parser depth failures are wrapped
as parse failures with the original json.limit cause. Filesystem, symlink,
or per-file read-limit errors may still use the existing filesystem/validation
diagnostics. Failed data loading preserves previous output; check does not
create output parents or publish files.
