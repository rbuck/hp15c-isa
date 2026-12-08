"""Shared validation and presentation of the HP-15C asset catalog."""
from html import escape
from pathlib import Path
import tomllib

ROOT = Path(__file__).resolve().parents[1]


def load(path):
    return tomllib.loads((ROOT / path).read_text(encoding="utf-8"))


def require(condition, message):
    if not condition:
        raise ValueError(message)


def inventory():
    symbols = load("assets/symbols.toml")["symbols"]
    caps = load("assets/keycaps.toml")["keycaps"]
    markings = load("assets/markings.toml")["markings"]
    for name, value in symbols.items():
        require(isinstance(value, str) and bool(value.strip()), f"Invalid symbol: {name}")
    resolved = {}
    for name, cap in caps.items():
        parts = [{"text": cap}] if isinstance(cap, str) else cap["parts"]
        require(isinstance(parts, list) and bool(parts), f"Empty legend: {name}")
        result = []
        for part in parts:
            require(isinstance(part, dict) and len(part) == 1, f"Invalid part: {name}")
            kind, value = next(iter(part.items()))
            require(kind in ("text", "symbol", "superscript", "subscript"), f"Invalid part kind: {kind}")
            require(isinstance(value, str) and bool(value.strip()), f"Empty part: {name}")
            if kind == "symbol":
                require(value in symbols, f"Unknown symbol: {value}")
                kind, value = "text", symbols[value]
            result.append((kind, value))
        resolved[name] = result
    return symbols, resolved, markings


def text(parts):
    return ''.join(value if kind == 'text' else ('^' if kind == 'superscript' else '_') + '(' + value + ')' for kind, value in parts)


def html(parts):
    return ''.join(escape(value) if kind == 'text' else '<{0}>{1}</{0}>'.format('sup' if kind == 'superscript' else 'sub', escape(value)) for kind, value in parts)


def svg(parts):
    return ''.join(escape(value) if kind == 'text' else '<tspan baseline-shift="{}" font-size="70%">{}</tspan>'.format('super' if kind == 'superscript' else 'sub', escape(value)) for kind, value in parts)


def keyboard():
    spec = load("profiles/hp15c/keyboard.toml")
    _, caps, markings = inventory()
    used = []
    ids = {key['id'] for key in spec['keys']}
    for key in spec['keys']:
        fields = ('primary',) if key['id'] in ('on', 'shift_f', 'shift_g') else ('primary', 'shift_f', 'shift_g')
        require(set(fields) == set(key) & {'primary', 'shift_f', 'shift_g'}, f"Invalid legend coverage: {key['id']}")
        for field in fields:
            ref = key[field]
            require(ref in caps, f"Unknown keycap: {ref}")
            used.append(ref)
            key[field + '_parts'] = caps[ref]
            key[field] = text(caps[ref])
    require(len(used) == 111 and set(used) == set(caps), "Incomplete keycap coverage")
    for name, marking in markings.items():
        require(bool(marking['text'].strip()) and set(marking.get('keys', [])) <= ids, f"Invalid marking: {name}")
    return spec
