"""Render successful real-mode stack transformations from specification data."""
from html import escape
import re


def math_text(value):
    if value == "last_x":
        return "LAST X"
    value = escape(value.translate(str.maketrans({'-': '\u2212', '*': '\u00d7', '/': '\u00f7'})))
    return re.sub(r'\^([a-zA-Z]|\d+)', r'<tspan baseline-shift="super" font-size="70%">\1</tspan>', value)


def stack_svg(effect, side_effects=None):
    before = ["t", "z", "y", "x"]
    after = effect["after"]
    if len(after) != 4 or not all(isinstance(v, str) and v for v in after):
        raise ValueError("Stack effect requires four nonempty expressions (T, Z, Y, X)")
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 420 238" role="img" aria-label="Stack transformation" font-family="Arial, sans-serif">',
             '<g fill="#444444" font-size="16" text-anchor="middle"><text x="104" y="23">Before</text><text x="316" y="23">After</text></g>',
             '<path d="M185 130 H235 M226 122 L235 130 L226 138" stroke="#555555" stroke-width="2" fill="none"/>']
    for i, (name, old, new) in enumerate(zip("TZYX", before, after)):
        y = 39 + i * 45
        for x, value, label_x in ((42, old, 27), (254, new, 393)):
            changed = x == 254 and old != new and new != "pending"
            fill = "#dbe8f4" if changed else "#f1f1f1"
            parts.append(f'<rect x="{x}" y="{y}" width="124" height="38" rx="3" fill="{fill}" stroke="#999999" stroke-width="1.3"/>')
            parts.append(f'<text x="{label_x}" y="{y+25}" fill="#444444" font-size="15" text-anchor="middle">{name}</text>')
            parts.append(f'<text x="{x+62}" y="{y+25}" fill="#222222" font-size="18" text-anchor="middle">{math_text(value)}</text>')
    if (side_effects or {}).get("last_x") == "save_x":
        parts[0] = parts[0].replace("420 238", "420 260")
        parts.append('<text x="210" y="244" fill="#444444" font-size="15" text-anchor="middle">LAST X &#8592; x</text>')
    return ''.join(parts) + '</svg>'
