"""Render portable SVG keyboard artwork from the physical key catalog."""

from html import escape


def key_art(key, x=0, y=0, width=72, height=66):
    primary = escape(key['primary'])
    upper = escape(key.get('shift_f', ''))
    lower = escape(key.get('shift_g', ''))
    fill = {'shift_f': '#d5a43b', 'shift_g': '#4384ae'}.get(key['id'], '#292827')
    ink = '#171717' if key['id'] in ('shift_f', 'shift_g') else '#ffffff'
    size = 13 if len(primary) > 4 else 17
    return f'''<g transform="translate({x} {y})">
<title>{escape(key['id'])}: {primary}</title>
<text x="{width/2}" y="12" fill="#edc16b" font-size="11">{upper}</text>
<rect x="2" y="17" width="{width-4}" height="{height-19}" rx="5" fill="#101010"/>
<rect x="4" y="19" width="{width-8}" height="{height-24}" rx="4" fill="{fill}" stroke="#64605a"/>
<path d="M9 24 H{width-9}" stroke="#ffffff" stroke-opacity=".23"/>
<text x="{width/2}" y="{height/2+5}" font-size="{size}" fill="{ink}">{primary}</text>
<text x="{width/2}" y="{height-11}" font-size="11" fill="#8fc9f1">{lower}</text>
</g>'''


def keyboard_svg(keys, rows, columns):
    pitch_x, pitch_y, margin = 78, 73, 14
    width = columns * pitch_x + 2 * margin
    height = rows * pitch_y + 2 * margin
    artwork = ''.join(key_art(key, margin + (key['column']-1)*pitch_x,
                              margin + (key['row']-1)*pitch_y,
                              72, 66 + (key['row_span']-1)*pitch_y)
                      for key in keys)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" role="img" aria-label="HP-15C physical keyboard layout" font-family="sans-serif" text-anchor="middle">
<rect x="1" y="1" width="{width-2}" height="{height-2}" rx="10" fill="#302a24" stroke="#a6a6a6" stroke-width="2"/>
{artwork}</svg>'''
