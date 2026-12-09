"""Render the shared, restricted chapter markup as an offline HTML manual."""

from html import escape
from pathlib import Path
import re

from instruction_reference import INDEX_SCRIPT, render_entries, render_index

PARTS = ("foundations", "machine", "reference", "programming", "conformance")


# Match complete, nonempty inline spans. Code is opaque; punctuation is allowed.
INLINE = re.compile(r"`([^`\n]+)`|(?<!\w)\*([^*\n]+)\*(?!\w)|(?<!\w)_([^_\n]+)_(?!\w)")


def render_inline(text):
    """Render the supported inline subset, escaping every source fragment."""
    parts = []
    end = 0
    for match in INLINE.finditer(text):
        parts.append(escape(text[end:match.start()]))
        tag = ("code", "strong", "em")[match.lastindex - 1]
        parts.append(f"<{tag}>{escape(match[match.lastindex])}</{tag}>")
        end = match.end()
    parts.append(escape(text[end:]))
    return "".join(parts)


def render(manual, catalog):
    navigation = []
    content = []
    serial = 0
    figure_serial = 0
    paragraph = []
    items = []

    def flush():
        if paragraph:
            content.append("<p>" + render_inline(" ".join(paragraph)) + "</p>")
            paragraph.clear()
        if items:
            content.append("<ul>" + "".join(f"<li>{render_inline(i)}</li>" for i in items) + "</ul>")
            items.clear()

    def chapter(path):
        nonlocal serial, figure_serial
        for line in path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line:
                flush()
            elif match := re.fullmatch(r'#include "([a-z]+\.typ)"', line):
                flush()
                chapter(path.parent / match[1])
            elif match := re.fullmatch(r"(={1,3}) (.+)", line):
                flush()
                serial += 1
                level = len(match[1])
                anchor = f"section-{serial}"
                title = render_inline(match[2])
                navigation.append(f'<a class="level-{level}" href="#{anchor}">{title}</a>')
                content.append(f'<h{level+1} id="{anchor}">{title}</h{level+1}>')
            elif match := re.fullmatch(r'#figure\(image\("\.\./figures/([a-z-]+\.svg)", width: 100%\), caption: \[(.+)\]\)', line):
                flush()
                figure_serial += 1
                artwork = (manual / "figures" / match[1]).read_text(encoding="utf-8")
                content.append(f'<figure class="architecture-figure">{artwork}<figcaption>Figure {figure_serial}. {render_inline(match[2])}</figcaption></figure>')
            elif line == "_Pending specification._":
                flush()
                content.append('<p class="pending">Pending specification.</p>')
            elif line.startswith("- "):
                if paragraph:
                    flush()
                items.append(line[2:])
            elif line.startswith("#"):
                raise ValueError(f"Unsupported chapter markup: {path}: {line}")
            else:
                if items:
                    flush()
                paragraph.append(line)
        flush()

    for part in PARTS:
        chapter(manual / "chapters" / f"{part}.typ")
        if part == "reference":
            navigation.append('<a class="level-2" href="#keyboard-art">Physical keyboard layout</a>')
            content.append('<h3 id="keyboard-art">Physical keyboard layout</h3>')
            content.append('<figure class="keyboard-art">' + (manual / "build/images/keyboard.svg").read_text(encoding="utf-8") + '<figcaption>Generated from the provisional physical keyboard catalog. Schematic, not a facsimile.</figcaption></figure>')
            navigation.append('<a class="level-2" href="#inventory">Specification inventory</a>')
            content.append('<h3 id="inventory">Specification inventory</h3>')
            content.append('<p>Catalog coverage is not a claim of historical conformance.</p>')
            content.append('<div class="metrics">' + "".join(
                f'<div><strong>{catalog[key]}</strong>{label}</div>'
                for key, label in (("instruction_count", "Instruction variants"),
                                   ("key_count", "Physical keys"),
                                   ("mapping_count", "Keystroke mappings"))
            ) + '</div>')
            for key in ("keyboard", "keystrokes"):
                content.append(f'<p>Historical {key} status: {escape(catalog[key]["status"])}.</p>')
            navigation.append('<a class="level-2" href="#instruction-reference">Instruction reference entries</a>')
            content.append('<h3 id="instruction-reference">Instruction reference entries</h3>')
            content.append('<p>One entry per instruction variant. Historical mappings are provisional; illustrated sequences are representative forms.</p>')
            navigation.append('<a class="level-2" href="#instruction-index">Alphabetical instruction index</a>')
            content.append(render_index(catalog["instructions"]))
            content.append(render_entries(catalog["instructions"], manual / "build"))
    css = (manual / "style.css").read_text(encoding="utf-8")
    version = escape(catalog["isa"]["version"])
    status = escape(catalog["isa"]["status"])
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>iQ-15C Architecture Reference Manual</title><style>{css}</style></head>
<body><aside><a class="brand" href="#top">iQ-15C <small>ISA REFERENCE</small></a>
<p class="version">Version {version} / {status}</p>
<nav aria-label="Contents">{''.join(navigation)}</nav></aside>
<main id="top"><header><p class="eyebrow">ARCHITECTURE REFERENCE MANUAL</p>
<h1>iQ-15C Instruction Set Architecture</h1><p>Version {version} / {status}</p></header>
{''.join(content)}</main>{INDEX_SCRIPT}</body></html>
'''
