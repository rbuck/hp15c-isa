# HP-15C asset inventory

Shared presentation inventory for the historical HP-15C profile.

The 39 physical keys and 111 legends are transcribed from the supplied table. CSS-only glyphs are interpreted as Unicode; their original artwork was not inspected. RE capitalization is retained from HTML. Superscript minus and subtraction are normalized to U+2212; the mean overbar and permutation/combination subscripts are inferred typography. CLEAR text and grouping are inferred; display annunciators are omitted because the supplied keyboard table does not enumerate them. Positional codes are not program encodings.

All TOML files parse; legend and symbol references, geometry and counts were checked. Original transcription limitations remain.

## Integration

The authoritative geometry and historical catalog codes remain in
`profiles/hp15c/keyboard.toml`. Its legend fields reference `keycaps.toml`.
`tools/asset_inventory.py` resolves and validates these references for both tools.
Run `python tools/isa-gen/generate.py` to regenerate Rust assets and
`python tools/isa-publish/publish.py --format html` to publish the manual and
`docs/manual/build/assets.html`. The Rust profile exports `KEYCAPS`, `SYMBOLS`,
`MARKINGS`, `PhysicalKey::legends()` and `PhysicalKey::position_code()`.
Plain text uses explicit ^(...) and _(...) notation for scripts; HTML uses
sup/sub elements. Existing `keycode()` values are unchanged.
