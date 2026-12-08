#!/usr/bin/env python

"""Validate the ISA catalog and generate semantic Rust instructions."""

import argparse
import re
import subprocess
import tomllib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from asset_inventory import keyboard as asset_keyboard, inventory, html as legend_html, text as legend_text

ROOT = Path(__file__).resolve().parents[2]
OUTPUT = ROOT / "src/generated/instruction.rs"
ASSET_OUTPUT = ROOT / "src/profiles/hp15c/generated/assets.rs"
KEYBOARD_OUTPUT = ROOT / "src/profiles/hp15c/generated/keyboard.rs"
KEYSTROKE_OUTPUT = ROOT / "src/profiles/hp15c/generated/keystrokes.rs"
OPERANDS = {
    "Digit", "FormatPrecision", "FlagSelector", "Label", "Register",
    "StorageOperation", "MatrixId",
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def load_catalog():
    for path in sorted((ROOT / "isa").rglob("*.toml")):
        require(path.read_bytes().isascii(), f"Non-ASCII source: {path}")
    spec = tomllib.loads((ROOT / "isa/isa.toml").read_text(encoding="ascii"))
    rows = spec["instructions"]
    require(isinstance(rows, list) and rows, "Missing instructions")
    variants = set()
    signatures = set()
    for row in rows:
        variant = row["variant"]
        mnemonic = row["mnemonic"]
        operands = row["operands"]
        fixed = row.get("fixed_tokens", [])
        require(re.fullmatch(r"[A-Z][A-Za-z0-9]*", variant), variant)
        require(variant not in variants, f"Duplicate variant: {variant}")
        require(re.fullmatch(r"[A-Z][A-Z0-9]*|\.|", mnemonic), variant)
        require(mnemonic or (variant == "Digit" and operands == ["Digit"] and not fixed), variant)
        require(isinstance(operands, list) and all(o in OPERANDS for o in operands), variant)
        require(isinstance(fixed, list) and all(isinstance(t, str) and t and t.isascii() and not any(c.isspace() for c in t) for t in fixed), variant)
        require(type(row["programmable"]) is bool, variant)
        for field in ("category", "status"):
            require(isinstance(row[field], str) and bool(row[field]), f"{variant}: {field}")
        if "stack_effect" in row:
            effect = row["stack_effect"]
            require(isinstance(effect, dict) and set(effect) in (
                {"scope", "after"}, {"scope", "cases"},
                {"scope", "after", "imaginary_after", "imaginary_initialization"}), f"{variant}: invalid stack effect")
            require(isinstance(effect["scope"], str) and effect["scope"].strip(),
                    f"{variant}: missing stack scope")
            if "imaginary_after" in effect:
                imaginary = effect["imaginary_after"]
                require(isinstance(imaginary, list) and len(imaginary) == 4 and all(
                    isinstance(value, str) and value.strip() for value in imaginary),
                    f"{variant}: expected four imaginary stack expressions")
                require(effect["imaginary_initialization"] in ("zero_if_inactive", "preserve"),
                        f"{variant}: invalid imaginary initialization")
            cases = effect.get("cases")
            if "cases" in effect:
                require(isinstance(cases, list) and len(cases) == 2 and all(
                    isinstance(case, dict) and set(case) == {"when", "after"} for case in cases),
                    f"{variant}: invalid stack cases")
                require([case["when"] for case in cases] == ["stack_lift_enabled", "stack_lift_disabled"],
                        f"{variant}: stack cases must cover both incoming lift states")
            else:
                cases = [effect]
            for case in cases:
                after = case["after"]
                require(isinstance(after, list) and len(after) == 4 and all(
                    isinstance(value, str) and value.strip() for value in after),
                    f"{variant}: expected four stack expressions")
        if "entry_transition" in row:
            transition = row["entry_transition"]
            require(row["category"] == "number_entry", f"{variant}: unexpected entry transition")
            require(isinstance(transition, dict) and set(transition) == {"status", "cases"},
                    f"{variant}: invalid entry transition")
            require(transition["status"] in ("provisional", "verified"), f"{variant}: invalid entry status")
            cases = transition["cases"]
            required = {"when", "next", "stack", "action"}
            require(isinstance(cases, list) and all(
                isinstance(case, dict) and required <= set(case) <= required | {"guard"}
                for case in cases), f"{variant}: invalid entry cases")
            states = {"inactive", "mantissa", "exponent"}
            require({case["when"] for case in cases} == states,
                    f"{variant}: entry cases must cover all three states")
            guard_pairs = {
                ("EnterExponent", "mantissa"): {"eex_eligible", "not_eex_eligible"},
                ("Backspace", "exponent"): {"exponent_digits_present", "no_exponent_digits"},
            }
            for state in states:
                guards = [case.get("guard", "always") for case in cases if case["when"] == state]
                allowed = guard_pairs.get((variant, state), {"always"})
                require(len(guards) == len(set(guards)) and set(guards) == allowed,
                        f"{variant}: incomplete or overlapping guards for {state}")
            for case in cases:
                require(case["next"] in ("inactive", "mantissa", "exponent", "pending"),
                        f"{variant}: invalid next entry state")
                require(case["stack"] in ("conditional_lift", "replace_x", "preserve", "pending"),
                        f"{variant}: invalid entry stack effect")
                require(isinstance(case["action"], str) and case["action"].strip(),
                        f"{variant}: missing entry action")
        if "side_effects" in row:
            effects = row["side_effects"]
            require(isinstance(effects, dict) and {"last_x", "stack_lift", "storage", "status"} <= set(effects) <= {"last_x", "stack_lift", "storage", "status", "mode", "program_counter", "flags"},
                    f"{variant}: invalid side effects fields")
            for field, allowed in (("last_x", ("save_x", "preserve", "pending")),
                                   ("stack_lift", ("enable", "disable", "preserve", "pending")),
                                   ("storage", ("preserve", "read", "write", "read_write", "exchange",
                                                "read_statistics", "write_statistics", "read_write_statistics", "pending")),
                                   ("status", ("provisional", "verified"))):
                require(effects[field] in allowed, f"{variant}: invalid {field}")
            if "mode" in effects:
                require(effects["mode"] in ("preserve", "fix", "sci", "eng", "degrees", "radians", "gradians"),
                        f"{variant}: invalid mode effect")
            if "flags" in effects:
                require(effects["flags"] in ("set", "clear", "test", "preserve"),
                        f"{variant}: invalid flag effect")
            if "program_counter" in effects:
                require(effects["program_counter"] in (
                    "advance", "conditional_skip", "branch", "call", "indirect_branch",
                    "indirect_call", "return_or_stop", "stop", "pause_then_advance"),
                    f"{variant}: invalid program counter effect")
        if "exceptions" in row:
            require(isinstance(row["exceptions"], list) and all(
                isinstance(item, str) and item.strip() for item in row["exceptions"]),
                f"{variant}: invalid exceptions")
        if "semantics" in row:
            semantics = row["semantics"]
            require(isinstance(semantics, dict) and set(semantics) == {"summary", "scope", "status"},
                    f"{variant}: invalid semantics fields")
            for field in ("summary", "scope"):
                require(isinstance(semantics[field], str) and bool(semantics[field].strip()),
                        f"{variant}: invalid semantics {field}")
            require(semantics["status"] in ("provisional", "verified"),
                    f"{variant}: invalid semantics status")
        signature = (mnemonic, tuple(fixed), tuple(operands))
        require(signature not in signatures, f"Duplicate signature: {signature}")
        variants.add(variant)
        signatures.add(signature)
    return rows


def audit_transformations(rows):
    missing = []
    pending = []
    for row in rows:
        variant = row["variant"]
        effect = row.get("stack_effect")
        entry = row.get("entry_transition")
        if not effect and not entry:
            missing.append(variant)
        if effect:
            cases = effect.get("cases", [effect])
            if any("pending" in case["after"] for case in cases) or "pending" in effect.get("imaginary_after", []):
                pending.append(variant)
        if entry and any(case["next"] in ("pending", "conditional") or
                         case["stack"] == "pending" for case in entry["cases"]):
            pending.append(variant)
    pending = sorted(set(pending))
    print(f"Transformation metadata present: {len(rows) - len(missing)}/{len(rows)}")
    print(f"Explicitly unresolved transformations: {len(pending)}")
    for variant in pending:
        print(f"  {variant}")
    require(not missing, "Missing transformation metadata: " + ", ".join(missing))
    return pending


def load_keyboard():
    path = ROOT / "profiles/hp15c/keyboard.toml"
    require(path.read_bytes().isascii(), f"Non-ASCII source: {path}")
    spec = asset_keyboard()
    keyboard = spec["keyboard"]
    require(keyboard["model"] == "HP-15C", "Invalid keyboard model")
    require(type(keyboard["rows"]) is int and keyboard["rows"] == 4,
            "Expected four keyboard rows")
    require(type(keyboard["columns"]) is int and keyboard["columns"] == 10,
            "Expected ten keyboard columns")
    keys = spec["keys"]
    require(isinstance(keys, list) and len(keys) == 39,
            "Expected 39 physical keys")
    ids, codes, occupied = set(), set(), set()
    for key in keys:
        name = key["id"]
        require(isinstance(name, str) and re.fullmatch(r"[a-z][a-z0-9_]*", name),
                f"Invalid key identifier: {name}")
        require(name not in ids, f"Duplicate key identifier: {name}")
        ids.add(name)
        row, column, span, code = (key[field] for field in
                                   ("row", "column", "row_span", "keycode"))
        require(all(type(v) is int for v in (row, column, span, code)),
                f"Expected integer coordinates and keycode: {name}")
        require(1 <= row <= 4 and 1 <= column <= 10,
                f"Invalid key coordinates: {name}")
        require(span == (2 if name == "enter" else 1) and row + span <= 5,
                f"Invalid row span: {name}")
        if name == "enter":
            require((row, column) == (3, 6), "Invalid ENTER position")
        require(0 <= code <= 49 and code not in codes,
                f"Invalid or duplicate keycode: {name}")
        codes.add(code)
        for r in range(row, row + span):
            require((r, column) not in occupied, f"Overlapping key: {name}")
            occupied.add((r, column))
        for field in ("primary", "shift_f", "shift_g", "ascii"):
            if field != "primary" and field not in key:
                continue
            value = key[field]
            require(isinstance(value, str) and value.strip() and value.isprintable(),
                    f"Invalid {field} legend: {name}")
            if field == "ascii":
                require(value.isascii(), f"Non-ASCII fallback: {name}")
    require("enter" in ids, "Missing ENTER key")
    require(occupied == {(r, c) for r in range(1, 5) for c in range(1, 11)},
            "Incomplete keyboard grid")
    return keys


def render(rows):
    imports = sorted({operand for row in rows for operand in row["operands"]})
    lines = [
        "// Generated by tools/isa-gen/generate.py. Do not edit.",
        "",
        "use crate::operand::{" + ", ".join(imports) + "};",
        "",
        "/// A semantic calculator instruction.",
        "/// Independent of keyboard, assembly syntax, and native encoding.",
        "#[derive(Debug, Clone, Copy, PartialEq, Eq)]",
        "pub enum Instruction {",
    ]
    for row in rows:
        operands = row["operands"]
        suffix = "(" + ", ".join(operands) + ")" if operands else ""
        lines.append(f"    {row['variant']}{suffix},")
    lines.append("}")
    lines.extend(render_mnemonics(rows))
    lines.extend(render_display(rows))
    lines.extend(render_parse(rows))
    lines.extend(render_roundtrip_tests(rows))
    return "\n".join(lines) + "\n"



def mnemonic_variant(token):
    return {"": "Digit", ".": "DecimalPoint"}.get(token, token.title())


def render_mnemonics(rows):
    tokens = sorted({row["mnemonic"] for row in rows})
    names = [mnemonic_variant(token) for token in tokens]
    require(len(names) == len(set(names)), "Duplicate mnemonic identity")
    lines = [
        "",
        "/// Canonical mnemonic identity, independent of operand form.",
        "#[derive(Debug, Clone, Copy, PartialEq, Eq, Hash)]",
        "pub enum Mnemonic {",
    ]
    lines.extend(f"    {name}," for name in names)
    lines.extend([
        "}",
        "",
        "impl Mnemonic {",
        "    /// The canonical mnemonic token (empty for digit entry).",
        "    pub const fn as_str(self) -> &'static str {",
        "        match self {",
    ])
    for token, name in zip(tokens, names):
        lines.append(f'            Self::{name} => "{token}",')
    lines.extend([
        "        }",
        "    }",
        "}",
        "",
        "impl Instruction {",
        "    pub const fn mnemonic(self) -> Mnemonic {",
        "        match self {",
    ])
    for row in rows:
        pattern = "(..)" if row["operands"] else ""
        name = mnemonic_variant(row["mnemonic"])
        lines.append(f"            Self::{row['variant']}{pattern} => Mnemonic::{name},")
    lines.extend(["        }", "    }", "}"])
    return lines


def render_display(rows):
    lines = [
        "",
        "impl std::fmt::Display for Instruction {",
        "    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {",
        "        match self {",
    ]
    for row in rows:
        names = [f"operand{i}" for i in range(len(row["operands"]))]
        pattern = "(" + ", ".join(names) + ")" if names else ""
        tokens = [row["mnemonic"]] if row["mnemonic"] else []
        tokens += row.get("fixed_tokens", []) + ["{}"] * len(names)
        text = " ".join(tokens)
        args = ", " + ", ".join(names) if names else ""
        expression = f'write!(f, "{text}"{args})' if names else f'f.write_str("{text}")'
        lines.append(f"            Self::{row['variant']}{pattern} => {expression},")
    lines.extend(["        }", "    }", "}"])
    return lines


def render_parse(rows):
    lines = [
        "",
        "impl std::str::FromStr for Instruction {",
        "    type Err = crate::ParseInstructionError;",
        "",
        "    fn from_str(s: &str) -> Result<Self, Self::Err> {",
        "        use crate::operand_parse::parse_operand;",
        "        use crate::ParseInstructionError;",
        "",
        "        if !s.is_ascii() || s.contains(['\\n', '\\r']) {",
        "            return Err(ParseInstructionError::InvalidSyntax);",
        "        }",
        "        let tokens: Vec<_> = s.split_ascii_whitespace().collect();",
        "        match tokens.as_slice() {",
        "            [] => Err(ParseInstructionError::Empty),",
    ]
    # Fixed forms must precede variable forms of the same token count.
    groups = {}
    for row in sorted(rows, key=lambda r: len(r["operands"])):
        signature = (row["mnemonic"], tuple(row.get("fixed_tokens", [])), len(row["operands"]))
        groups.setdefault(signature, []).append(row)
    for group in groups.values():
        row = group[0]
        names = [f"operand{i}" for i in range(len(row["operands"]))]
        tokens = [row["mnemonic"]] if row["mnemonic"] else []
        tokens += row.get("fixed_tokens", [])
        pattern = ", ".join([f'"{t}"' for t in tokens] + names)
        args = ", ".join(f"parse_operand({name})?" for name in names)
        constructor = f"Self::{row['variant']}" + (f"({args})" if names else "")
        if len(group) > 1:
            lines.append(f"            [{pattern}] => {{")
            for candidate in group:
                types = candidate["operands"]
                values = [f"value{i}" for i in range(len(types))]
                patterns = ", ".join(f"Ok({v})" for v in values)
                calls = ", ".join(f"parse_operand::<{t}>({n})" for t, n in zip(types, names))
                if len(types) == 1:
                    patterns += ","
                    calls += ","
                lines.extend([
                    f"                if let ({patterns}) = ({calls}) {{",
                    f"                    return Ok(Self::{candidate['variant']}({', '.join(values)}));",
                    "                }",
                ])
            lines.extend(["                Err(ParseInstructionError::InvalidSyntax)", "            }"])
            continue
        arm = f"            [{pattern}] => Ok({constructor}),"
        if len(arm) <= 100:
            lines.append(arm)
        else:
            lines.extend([
                f"            [{pattern}] => {{",
                f"                Ok({constructor})",
                "            }",
            ])
    lines.extend([
        "            _ => Err(ParseInstructionError::InvalidSyntax),",
        "        }",
        "    }",
        "}",
    ])
    return lines


def canonical_forms(rows):
    values = {
        "Digit": [str(i) for i in range(10)],
        "FormatPrecision": [str(i) for i in range(10)],
        "FlagSelector": [str(i) for i in range(10)] + ["I"],
        "Label": list("ABCDE") + [str(i) for i in range(10)] + [f".{i}" for i in range(10)],
        "Register": [str(i) for i in range(10)] + [f".{i}" for i in range(10)] + ["I", "(I)"],
        "StorageOperation": list("+-*/"),
        "MatrixId": list("ABCDE"),
    }
    from itertools import product
    for row in rows:
        for operands in product(*(values[kind] for kind in row["operands"])):
            tokens = [row["mnemonic"]] if row["mnemonic"] else []
            yield " ".join(tokens + row.get("fixed_tokens", []) + list(operands))


def load_keystrokes(rows, keys):
    path = ROOT / "profiles/hp15c/keystrokes.toml"
    require(path.read_bytes().isascii(), f"Non-ASCII source: {path}")
    spec = tomllib.loads(path.read_text(encoding="ascii"))
    require(spec["keystrokes"]["model"] == "HP-15C", "Invalid keystroke model")
    forms = set(canonical_forms(rows))
    key_ids = {key["id"] for key in keys}
    mappings = spec["mappings"]
    require(isinstance(mappings, list) and mappings, "Missing keystroke mappings")
    seen, sequences = set(), set()
    for mapping in mappings:
        form, sequence = mapping["instruction"], mapping["keys"]
        require(isinstance(form, str) and form in forms and form not in seen,
                f"Invalid or duplicate instruction mapping: {form}")
        require(isinstance(sequence, list) and sequence and
                all(isinstance(key, str) and key in key_ids for key in sequence),
                f"Invalid key sequence: {form}")
        require(tuple(sequence) not in sequences, f"Duplicate key sequence: {form}")
        seen.add(form)
        sequences.add(tuple(sequence))
    return mappings


def render_roundtrip_tests(rows):
    lines = [
        "",
        "#[cfg(test)]",
        "mod roundtrip_tests {",
        "    use super::Instruction;",
        "",
        "    #[test]",
        "    fn canonical_forms() {",

    ]
    seen = set()
    for text in canonical_forms(rows):
        require(text not in seen, f"Ambiguous canonical form: {text}")
        seen.add(text)
        lines.append(f'        check("{text}");')
    lines.extend([
        "    }",
        "",
        "    fn check(form: &str) {",
        "        let instruction: Instruction = form.parse().unwrap();",
        "        assert_eq!(instruction.to_string(), form);",
        "        assert_eq!(instruction.to_string().parse(), Ok(instruction));",
        "    }",
        "}",
    ])
    return lines


def render_keyboard(keys):
    entries = [("".join(part.capitalize() for part in key["id"].split("_")),
                key["keycode"]) for key in keys]
    require(len({name for name, _ in entries}) == len(entries),
            "Duplicate generated physical key variant")
    lines = [
        "// Generated by tools/isa-gen/generate.py. Do not edit.",
        "",
        "/// A physical key in the historical HP-15C keyboard profile.",
        "#[derive(Debug, Clone, Copy, PartialEq, Eq, Hash)]",
        "pub enum PhysicalKey {",
    ]
    lines.extend(f"    {name}," for name, _ in entries)
    lines.extend([
        "}", "", "impl PhysicalKey {",
        "    /// Catalog keycode, not a native instruction byte encoding.",
        "    pub const fn keycode(self) -> u8 {",
        "        match self {",
    ])
    lines.extend(f"            Self::{name} => {code}," for name, code in entries)
    lines.extend([
        "        }", "    }", "",
        "    /// Resolve a catalog keycode to its physical key identity.",
        "    pub const fn from_keycode(code: u8) -> Option<Self> {",
        "        match code {",
    ])
    lines.extend(f"            {code} => Some(Self::{name})," for name, code in entries)
    lines.extend([
        "            _ => None,", "        }", "    }", "}", "",
        "#[cfg(test)]", "mod tests {", "    use super::PhysicalKey;", "",
        "    #[test]", "    fn keycode_roundtrip() {",
    ])
    lines.extend(f"        check(PhysicalKey::{name}, {code});" for name, code in entries)
    lines.extend([
        "        assert_eq!(PhysicalKey::from_keycode(255), None);",
        "    }", "", "    fn check(key: PhysicalKey, code: u8) {",
        "        assert_eq!(key.keycode(), code);",
        "        assert_eq!(PhysicalKey::from_keycode(code), Some(key));",
        "    }", "}", "",
    ])
    return "\n".join(lines)


def rust_string(value):
    return '"' + ''.join(
        chr(92) + 'u{' + format(ord(c), 'x') + '}' if not c.isascii()
        else chr(92) + c if c in ('"', chr(92)) else c
        for c in value) + '"'


def render_assets(keys):
    symbols, caps, markings = inventory()
    lines = ["// Generated by tools/isa-gen/generate.py. Do not edit.", "",
             "use super::PhysicalKey;", "",
             "#[derive(Debug, Clone, Copy, PartialEq, Eq)]",
             "pub struct Legend {", "    pub text: &'static str,",
             "    pub html: &'static str,", "}", "",
             "#[rustfmt::skip]", "pub const SYMBOLS: &[(&str, &str)] = &["]
    lines.extend(f"    ({rust_string(k)}, {rust_string(v)})," for k, v in symbols.items())
    lines.extend(["];", "", "#[rustfmt::skip]", "pub const KEYCAPS: &[(&str, Legend)] = &["])
    for name, parts in caps.items():
        lines.extend(["    (", f"        {rust_string(name)},", "        Legend {",
                      f"            text: {rust_string(legend_text(parts))},",
                      f"            html: {rust_string(legend_html(parts))},", "        },", "    ),"])
    lines.extend(["];", "", "#[rustfmt::skip]", "pub const MARKINGS: &[(&str, &str)] = &["])
    lines.extend(f"    ({rust_string(k)}, {rust_string(v['text'])})," for k, v in markings.items())
    lines.extend(["];", "", "#[rustfmt::skip]", "impl PhysicalKey {",
                  "    /// Historical row-column position, including digit keys.",
                  "    pub const fn position_code(self) -> u8 {", "        match self {"])
    for key in keys:
        name = ''.join(part.capitalize() for part in key['id'].split('_'))
        lines.append(f"            Self::{name} => {key['row'] * 10 + key['column'] % 10},")
    lines.extend(["        }", "    }", "", "    /// Primary, gold and blue legend assets, in that order.",
                  "    pub fn legends(self) -> [Option<Legend>; 3] {", "        match self {"])
    for key in keys:
        name = ''.join(part.capitalize() for part in key['id'].split('_'))
        lines.append(f"            Self::{name} => [")
        for field in ('primary', 'shift_f', 'shift_g'):
            parts = key.get(field + '_parts')
            if parts:
                index = list(caps.values()).index(parts)
                lines.append(f"                Some(KEYCAPS[{index}].1),")
            else:
                lines.append("                None,")
        lines.append("            ],")
    lines.extend(["        }", "    }", "}", ""])
    return "\n".join(lines)


def render_keystrokes(rows, mappings):
    # Match typed instructions directly, without formatting or parsing at runtime.
    from itertools import product
    domains = {
        "Digit": [(str(i), f"Digit::new({i}).unwrap()") for i in range(10)],
        "FormatPrecision": [(str(i), f"FormatPrecision::new({i}).unwrap()") for i in range(10)],
        "FlagSelector": [(str(i), f"FlagSelector::Direct(Digit::new({i}).unwrap())") for i in range(10)] + [("I", "FlagSelector::Index")],
        "Label": [(c, f"Label::{c}") for c in "ABCDE"] + [(prefix + str(i), f"Label::{variant}(Digit::new({i}).unwrap())") for prefix, variant in [("", "Digit"), (".", "Decimal")] for i in range(10)],
        "Register": [(prefix + str(i), f"Register::{variant}(Digit::new({i}).unwrap())") for prefix, variant in [("", "Digit"), (".", "Decimal")] for i in range(10)] + [("I", "Register::Index"), ("(I)", "Register::Indirect")],
        "MatrixId": [(c, f"MatrixId::{c}") for c in "ABCDE"],
        "StorageOperation": list(zip("+-*/", [f"StorageOperation::{v}" for v in ["Add", "Subtract", "Multiply", "Divide"]])),
    }
    expressions = {}
    for row in rows:
        for operands in product(*(domains[k] for k in row["operands"])):
            tokens = [row["mnemonic"]] if row["mnemonic"] else []
            form = " ".join(tokens + row.get("fixed_tokens", []) + [v[0] for v in operands])
            expr = "Instruction::" + row["variant"]
            if operands:
                expr += "(" + ", ".join(v[1] for v in operands) + ")"
            expressions[form] = expr
    matrix_import = ", MatrixId" if any("MatrixId" in row["operands"] for row in rows) else ""
    lines = [
        "// Generated by tools/isa-gen/generate.py. Do not edit.", "",
        "use super::PhysicalKey;",
        "use crate::{Digit, FormatPrecision, FlagSelector, Instruction, Label" + matrix_import + ", Register, StorageOperation};", "",
        "/// Provisional historical key sequence for an instruction.",
        "pub fn keystrokes(instruction: Instruction) -> Option<&'static [PhysicalKey]> {",
        "    use PhysicalKey::*;",
        "    match instruction {",
    ]
    # Private tuple fields prevent literal patterns for bounded operands.
    # Use guards only for expressions requiring bounded operand constructors.
    for mapping in mappings:
        expr = expressions[mapping["instruction"]]
        keys = ", ".join("".join(part.capitalize() for part in key.split("_")) for key in mapping["keys"])
        pattern = f"value if value == {expr}" if ".unwrap()" in expr else expr
        arm = f"        {pattern} => Some(&[{keys}]),"
        if len(arm) <= 100:
            lines.append(arm)
        else:
            lines.extend([f"        {pattern} => {{", f"            Some(&[{keys}])", "        }"])
    lines.extend(["        _ => None,", "    }", "}", "",
        "#[cfg(test)]", "mod tests {", "    use super::*;", "",
        "    #[test]", "    fn all_canonical_forms_have_keys() {"])
    for mapping in mappings:
        lines.append(f'        check("{mapping["instruction"]}");')
    lines.extend(["    }", "", "    fn check(form: &str) {",
        "        let instruction: Instruction = form.parse().unwrap();",
        "        assert!(!keystrokes(instruction).unwrap().is_empty());",
        "    }", "}", ""])
    return "\n".join(lines)


def format_rust(source):
    result = subprocess.run(
        ["rustfmt", "--edition", "2024", "--emit", "stdout"],
        input=source.encode("ascii"),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        cwd=ROOT,
        check=False,
    )
    require(result.returncode == 0,
            f"rustfmt failed: {result.stderr.decode(errors='replace')}")
    return result.stdout


def audit_side_effects(rows):
    unresolved = set()
    print("Architectural side effects (instruction variants):")
    for field in ("last_x", "stack_lift", "storage", "mode", "program_counter", "flags"):
        missing = sorted(row["variant"] for row in rows
                         if field not in row.get("side_effects", {}))
        pending = sorted(row["variant"] for row in rows
                         if row.get("side_effects", {}).get(field) == "pending")
        unresolved.update(missing + pending)
        print(f"  {field}: {len(missing)} missing, {len(pending)} pending")
        for variant in missing:
            print(f"    Missing: {variant}")
        for variant in pending:
            print(f"    Pending: {variant}")
    print(f"Variants with unresolved side effects: {len(unresolved)}/{len(rows)}")
    return unresolved


def audit_architecture(rows, keys, mappings):
    forms = list(canonical_forms(rows))
    require(len(forms) == len(set(forms)), "Duplicate canonical forms")
    missing = sorted(set(forms) - {mapping["instruction"] for mapping in mappings})
    print(f"Instruction variants: {len(rows)}")
    print(f"Canonical forms: {len(forms)}")
    print(f"Physical keys: {len(keys)}")
    print(f"Keystroke mappings: {len(mappings)}/{len(forms)}")
    for field in ("semantics", "side_effects"):
        absent = [row["variant"] for row in rows if field not in row]
        print(f"{field}: {len(rows) - len(absent)}/{len(rows)}")
        for variant in absent:
            print(f"  Missing: {variant}")
    for status in sorted({row["status"] for row in rows}):
        print(f"{status}: {sum(row['status'] == status for row in rows)}")
    print(f"Unmapped canonical forms: {len(missing)}")
    for form in missing:
        print(f"  {form}")
    unresolved = audit_side_effects(rows)
    pending = audit_transformations(rows)
    print("Native encoding verification: not tracked by the current catalog")
    return unresolved or pending


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--audit-architecture", action="store_true")
    parser.add_argument("--require-resolved-architecture", action="store_true",
                        help="Require resolved side effects and stack transformations")
    parser.add_argument("--audit-transformations", action="store_true")
    parser.add_argument("--require-resolved-transformations", action="store_true")
    args = parser.parse_args()
    try:
        rows = load_catalog()
        if args.audit_architecture or args.require_resolved_architecture:
            keys = load_keyboard()
            unresolved = audit_architecture(rows, keys, load_keystrokes(rows, keys))
            if args.require_resolved_architecture:
                require(not unresolved, "Unresolved architectural properties")
            return
        if args.audit_transformations or args.require_resolved_transformations:
            pending = audit_transformations(rows)
            if args.require_resolved_transformations:
                require(not pending, "Unresolved transformation metadata")
            return
        keys = load_keyboard()
        mappings = load_keystrokes(rows, keys)
        outputs = {
            OUTPUT: format_rust(render(rows)),
            KEYBOARD_OUTPUT: format_rust(render_keyboard(keys)),
            ASSET_OUTPUT: format_rust(render_assets(keys)),
            KEYSTROKE_OUTPUT: format_rust(render_keystrokes(rows, mappings)),
        }
        for path, expected in outputs.items():
            if args.check:
                require(path.is_file() and path.read_bytes() == expected,
                        f"Generated source is missing or stale: {path}")
            else:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(expected)
    except (ValueError, KeyError, TypeError, OSError) as error:
        parser.exit(1, f"ISA generation failed: {error}\n")
    print(f"Validated {len(rows)} instruction variants and {len(keys)} physical keys, {len(mappings)} keystroke mappings")


if __name__ == "__main__":
    main()
