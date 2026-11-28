# Code inspection and syntax highlighting

Every planned page exposes decoded plain text and code-block metadata. Syntax
highlighting is optional and disabled by default:

```toml
[markdown]
highlight = true
```

SiteConfig.highlight holds the validated boolean. Slug code blocks whose first
info-string word is exactly slug receive token spans and built-in CSS colors.
Additional info words remain metadata and do not execute anything. Unknown or
unlabelled languages, including differently cased Slug, retain the public
Markdown renderer's escaped plain-code output. Inline code is not highlighted.

## Inspection contract

Templates receive page.text and page.code_blocks. Plain text follows the
installed Markdown toText contract: decoded labels/image descriptions, literal
code/raw HTML text, newline block boundaries, and tabs between table cells.
It is not HTML and is not a normalized search index. Use normal escaped variables:

```mustache
<pre>{{page.text}}</pre>
{{#page.code_blocks}}<p>{{language}} at line {{line}}</p>{{/page.code_blocks}}
```

Each code block has text, info, language, span, line, and column. Blocks are
ordered by tree/source occurrence and include fenced and indented blocks,
including blocks inside quotes and lists. Inline code spans are excluded.
Language is the first ASCII-whitespace-separated info word. Text preserves the
parser's decoded content and normalized newlines; info retains the parser's
info string. This is not a byte-for-byte original-source extraction API.

Span uses original-body Unicode-scalar coordinates and may be nil for a
constructed tree. Line/column describe the block's source occurrence; line adds
the frontmatter offset. Constructed blocks without provenance fall back to the
first body line and column one. The public tree does not distinguish fenced and
indented blocks as separate variants, so the API exposes both consistently.

ssg.inspection.inspect(document, page) returns Inspection {text, headings, code_blocks}; headings contains decoded heading
labels even when heading IDs are disabled.
site.plan exposes a map keyed by content-relative page source as plan.analysis.
Only included pages appear; rediscovery/replanning refreshes all values. The
renderer accepts an optional Inspection after the Prepared heading outline,
then a highlighted boolean. Standalone calls default to unhighlighted output.
Use site.plan for normal configured rendering. text/code_blocks are protected
derived frontmatter properties, like html.

## Tokenizer and renderer

ssg.highlight.tokens(source) returns lossless display tokens with kind, text,
start, and end; positions are Unicode-scalar offsets into code text. Kinds are
keyword, string, comment, number, identifier, operator, and space. The tokenizer
recognizes common Slug keywords, line/block comments, quoted/raw/triple strings,
byte strings, numeric runs, and punctuation. Incomplete snippets are displayed
without compilation. Interpolated strings are treated as string text; expressions
inside interpolation are not parsed recursively. Unicode characters are retained
conservatively in identifier runs. This is a tolerant display tokenizer, not the
compiler lexer or a semantic validator; some malformed/interpolated constructs
may have approximate colors. Token text concatenates exactly to the input.

Every token is escaped before HTML emission. The renderer uses only fixed tok-*
classes; code never supplies tags or class names. Code is never evaluated,
imported, compiled, or passed to a subprocess, regardless of its language/info.
ssg.highlight.code renders escaped token spans for a snippet.

The installed compiler lexer is internal Rust with no installed Slug callable
surface. The Markdown renderer has no code callback or trusted-HTML node. The
application therefore uses a narrow public-tree adapter: validate/render the
whole document with Markdown first, delegate ordinary leaf blocks to that safe
renderer, and compose validated list/item/quote containers around highlighted
code. Tight-list paragraphs remove only the renderer's fixed paragraph wrapper;
this contract is covered by parity tests. There is no regex scan/replacement of
arbitrary rendered HTML, placeholder insertion, or raw-HTML escape bypass.
Unknown languages remain entirely delegated. When no Slug block exists, return
the library-rendered document unchanged.

ssg.highlight.render(document, enabled=false) exposes that adapter. The adapter
currently uses the public renderer's default URL/HTML policy and supports the
current public block variants. Future Markdown container changes require a
contract review; new rendering policy options would need explicit propagation.

## Limits and failures

Tokenization accepts at most 64 KiB UTF-8 per snippet. Highlighted snippet and
whole-document output are each bounded to 1 MiB, including added spans. Existing
Markdown byte/depth/node/output limits still validate the input first. Exceeded
highlighter bounds throw ssg.highlight / SSG-HIGHLIGHT-001 before publication;
other Markdown/configuration errors retain existing diagnostics. Build errors
preserve previous output, and check performs no publication.

The limits do not bound final template output or aggregate build memory. This
increment does not enable raw Markdown HTML, execute documentation examples,
or install any compiler/native/runtime component.
