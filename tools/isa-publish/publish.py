#!/usr/bin/env python
"""Build the architecture reference manual from the ISA catalogs."""

import argparse
import json
from pathlib import Path
import subprocess
import tomllib
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from asset_inventory import keyboard as asset_keyboard, inventory, html as legend_html

from html_manual import render
from keyboard_art import keyboard_svg
from instruction_reference import entries

ROOT = Path(__file__).resolve().parents[2]
MANUAL = ROOT / "docs/manual"


def load(path):
    with (ROOT / path).open("rb") as stream:
        return tomllib.load(stream)


def generate():
    isa = load("isa/isa.toml")
    keyboard = asset_keyboard()
    keystrokes = load("profiles/hp15c/keystrokes.toml")
    data = {
        "isa": isa["isa"],
        "instruction_count": len(isa["instructions"]),
        "keyboard": keyboard["keyboard"],
        "key_count": len(keyboard["keys"]),
        "keystrokes": keystrokes["keystrokes"],
        "mapping_count": len(keystrokes["mappings"]),
    }
    target = MANUAL / "build/catalog.json"
    target.parent.mkdir(parents=True, exist_ok=True)
    (target.parent / "keyboard.svg").write_text(
        keyboard_svg(keyboard["keys"], keyboard["keyboard"]["rows"],
                     keyboard["keyboard"]["columns"]), encoding="utf-8"
    )
    symbols, caps, markings = inventory()
    from html import escape
    sections = []
    for title, values in (("Symbols", {k: escape(v) for k, v in symbols.items()}),
                          ("Keycaps", {k: legend_html(v) for k, v in caps.items()}),
                          ("Markings", {k: escape(v["text"]) for k, v in markings.items()})):
        sections.append(f"<h2>{title}</h2><dl>" + "".join(f"<dt>{escape(k)}</dt><dd>{v}</dd>" for k, v in values.items()) + "</dl>")
    (target.parent / "assets.html").write_text(
        "<!doctype html><html lang=\"en\"><meta charset=\"utf-8\"><title>HP-15C assets</title><h1>HP-15C asset reference</h1>"
        + (target.parent / "keyboard.svg").read_text(encoding="utf-8") + "".join(sections) + "</html>", encoding="utf-8")
    data["instructions"] = entries(isa["instructions"], keyboard["keys"],
                                   keystrokes["mappings"], target.parent)
    target.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return target


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--generate-only", action="store_true")
    parser.add_argument("--format", choices=("pdf", "html", "all"), default="all")
    args = parser.parse_args()
    try:
        target = generate()
        print(f"Generated {target.relative_to(ROOT)}")
        if not args.generate_only and args.format in ("html", "all"):
            html = target.parent / "manual.html"
            html.write_text(render(MANUAL, json.loads(target.read_text(encoding="utf-8"))), encoding="utf-8")
            print(f"Generated {html.relative_to(ROOT)}")
        if not args.generate_only and args.format in ("pdf", "all"):
            subprocess.run(
                ["typst", "compile", "--root", str(MANUAL),
                 str(MANUAL / "main.typ"), str(MANUAL / "build/manual.pdf")],
                check=True,
            )
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"isa-publish: {error}\n")


if __name__ == "__main__":
    main()
