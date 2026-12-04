"""Render scalar and complex stack transformations from specification data."""
from html import escape
import re


def math_text(value):
    if value == "last_x":
        return "LAST X"
    value = escape(value.translate(str.maketrans({'-': '\u2212', '*': '\u00d7', '/': '\u00f7'})))
    return re.sub(r'\^([a-zA-Z]|\d+)', r'<tspan baseline-shift="super" font-size="70%">\1</tspan>', value)


def stack_svg(effect, side_effects=None):
    if "imaginary_after" in effect:
        return complex_stack_svg(effect, side_effects)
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


def complex_stack_svg(effect, side_effects=None):
    """Render both components using the same destination-change rule."""
    real = effect["after"]
    imaginary = effect["imaginary_after"]
    for values in (real, imaginary):
        if len(values) != 4 or not all(isinstance(v, str) and v for v in values):
            raise ValueError("Complex stack requires four expressions per component")
    note = effect["imaginary_initialization"] == "zero_if_inactive"
    save = (side_effects or {}).get("last_x") == "save_x"
    height = 238 + 22 * (note + save)
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 420 {height}" role="img" aria-label="Complex stack transformation" font-family="Arial, sans-serif">']
    for center, label in ((104, "Before"), (316, "After")):
        parts.append(f'<text x="{center}" y="18" font-size="16" text-anchor="middle" fill="#444444">{label}</text>')
        for offset, component in ((-34, "Real"), (34, "Imaginary")):
            parts.append(f'<text x="{center+offset}" y="37" font-size="12" text-anchor="middle" fill="#444444">{component}</text>')
    parts.append('<path d="M185 139 H235 M226 131 L235 139 L226 147" stroke="#555555" stroke-width="2" fill="none"/>')
    for i, name in enumerate("TZYX"):
        y = 47 + i * 45
        old = (name.lower(), "i" + name.lower())
        new = (real[i], imaginary[i])
        for base, values, label_x in ((38, old, 24), (250, new, 396)):
            parts.append(f'<text x="{label_x}" y="{y+25}" fill="#444444" font-size="15" text-anchor="middle">{name}</text>')
            for j, value in enumerate(values):
                x = base + j * 68
                changed = base == 250 and value != old[j] and value != "pending"
                fill = "#dbe8f4" if changed else "#f1f1f1"
                parts.append(f'<rect x="{x}" y="{y}" width="64" height="38" rx="3" fill="{fill}" stroke="#999999" stroke-width="1.3"/>')
                parts.append(f'<text x="{x+32}" y="{y+25}" fill="#222222" font-size="18" text-anchor="middle">{math_text(value)}</text>')
    y = 244
    if note:
        parts.append(f'<text x="210" y="{y}" fill="#444444" font-size="12" text-anchor="middle">Initial imaginary values are zero if complex mode was inactive.</text>')
        y += 22
    if save:
        parts.append(f'<text x="210" y="{y}" fill="#444444" font-size="15" text-anchor="middle">LAST X saved</text>')
    return ''.join(parts) + '</svg>'
