# isa-publish

Build the iQ-15C Architecture Reference Manual from the authoritative ISA
and historical profile catalogs. This tool does not modify Rust sources.

## Requirements

- Python 3.11 or later (standard library only).
- Typst CLI on PATH.

On macOS, Typst can be installed with `brew install typst`.

From the repository root:

```sh
python tools/isa-publish/publish.py --generate-only
python tools/isa-publish/publish.py
```

The first command generates the catalog summary without requiring Typst.
The second also compiles `docs/manual/build/publication/manual.pdf`.
Generated data and PDFs are ignored by Git. The Typst source is maintained
in `docs/manual/`. The manual includes the approved preamble and five architectural parts.
Pending sections are explicitly marked until their specification is available.

## HTML edition

```sh
python tools/isa-publish/publish.py --format html
open docs/manual/build/publication/index.html
```

The final publication files are written directly to `docs/manual/build/publication/`,
separate from generated catalog data and illustrations.
The default builds HTML and PDF. Use `--format pdf` for PDF only.
HTML is self-contained and requires no Typst installation or network access.
Both editions share chapter sources. The HTML renderer supports the current
restricted chapter markup (headings, paragraphs, lists, includes and pending
markers); extend it explicitly as richer reference components are introduced.

Inline chapter markup supports non-nested bold (`*term:*`), emphasis
(`_text_`) and code (backticks). Punctuation inside spans is supported.
Generated SVGs are stored in `docs/manual/build/images/`; catalog paths
are relative to `build/`. HTML continues to embed SVGs.
Identical legacy SVG copies in the build root are removed on regeneration;
modified or unrelated files are preserved.

Run publishing regression tests with:

```sh
python -m unittest discover -s tools/isa-publish -v
```
