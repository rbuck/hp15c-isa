#!/usr/bin/env python
"""Build the architecture reference manual from the ISA catalogs."""

import argparse
import json
from pathlib import Path
import subprocess
import tomllib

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
    keyboard = load("profiles/hp15c/keyboard.toml")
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
