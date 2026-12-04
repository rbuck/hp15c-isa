"""Render successful real-mode stack transformations from specification data."""
from html import escape


def stack_svg(effect):
    before = ["t", "z", "y", "x"]
    after = effect["after"]
    if len(after) != 4 or not all(isinstance(v, str) and v for v in after):
        raise ValueError("Stack effect requires four nonempty expressions (T, Z, Y, X)")
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 360 166" role="img" aria-label="Stack transformation" font-family="sans-serif">',
             '<rect width="360" height="166" rx="8" fill="#f8fafc"/>',
             '<g fill="#334155" font-size="12" text-anchor="middle"><text x="95" y="20">Before</text><text x="265" y="20">After</text></g>',
             '<path d="M158 89 H201 M194 83 L201 89 L194 95" stroke="#64748b" stroke-width="2" fill="none"/>']
    for i, (name, old, new) in enumerate(zip("TZYX", before, after)):
        y = 30 + i * 32
        for x, value in ((30, old), (200, new)):
            changed = x == 200 and old != new
            fill = "#dbeafe" if changed else "#ffffff"
            parts.append(f'<rect x="{x}" y="{y}" width="130" height="27" rx="4" fill="{fill}" stroke="#94a3b8"/>')
            parts.append(f'<text x="{x+10}" y="{y+18}" fill="#64748b" font-size="11">{name}</text>')
            parts.append(f'<text x="{x+72}" y="{y+18}" fill="#0f172a" font-size="14" text-anchor="middle">{escape(value)}</text>')
    return ''.join(parts) + '</svg>'
