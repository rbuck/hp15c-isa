"""Build reference entries using the canonical form enumerator from isa-gen."""

from html import escape
from pathlib import Path
import runpy

from keyboard_art import key_art
from stack_art import stack_svg


def entries(rows, keys, mappings, output):
    (output / "images").mkdir(parents=True, exist_ok=True)
    generator = runpy.run_path(str(Path(__file__).resolve().parents[1] / "isa-gen/generate.py"))
    rows = generator["load_catalog"]()
    forms = generator["canonical_forms"]
    by_form = {m["instruction"]: m["keys"] for m in mappings}
    by_key = {k["id"]: k for k in keys}
    result = []
    for row in rows:
        entry = dict(row)
        entry["syntax"] = " ".join(([row["mnemonic"]] if row["mnemonic"] else [])
                                   + row.get("fixed_tokens", [])
                                   + [f"<{o}>" for o in row["operands"]])
        entry["forms"] = []
        for form in forms([row]):
            sequence = by_form.get(form, [])
            entry["forms"].append({"instruction": form, "keys": sequence})
        example = next((f for f in entry["forms"] if f["keys"]), None)
        entry["example"] = example
        if example:
            sequence = example["keys"]
            width = 78 * len(sequence) + 12
            art = ''.join(key_art(by_key[k], 6 + i * 78, 4) for i, k in enumerate(sequence))
            svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} 74" '
                   f'font-family="sans-serif" text-anchor="middle" role="img" '
                   f'aria-label="{escape(", ".join(sequence))}">'
                   f'<rect width="{width}" height="74" rx="6" fill="#302a24"/>{art}</svg>')
            filename = f'images/keys-{row["variant"]}.svg'
            (output / filename).write_text(svg, encoding="utf-8")
            entry["art"] = filename
        if "stack_effect" in row:
            effect = row["stack_effect"]
            entry["stack_diagrams"] = []
            for i, case in enumerate(effect.get("cases", [effect])):
                filename = f'images/stack-{row["variant"]}-{i}.svg'
                (output / filename).write_text(stack_svg(case, row.get("side_effects")), encoding="utf-8")
                entry["stack_diagrams"].append({
                    "art": filename,
                    "condition": case.get("when", "").replace("_", " "),
                })
        result.append(entry)
    return result


def render_entries(entries, build):
    sections = []
    for entry in entries:
        e = entry
        variant = escape(e["variant"])
        syntax = escape(e["syntax"])
        category = escape(e["category"].replace("_", " "))
        operands = escape(", ".join(e["operands"]) or "None")
        example = e["example"]
        art = ""
        if example:
            art = ('<figure class="key-sequence">' + (build / e["art"]).read_text(encoding="utf-8")
                   + f'<figcaption>Example: <code>{escape(example["instruction"])}</code></figcaption></figure>')
        stack = ""
        for diagram in e.get("stack_diagrams", []):
            condition = diagram["condition"]
            stack += ('<figure class="stack-diagram">'
                      + (f'<h5>Incoming {escape(condition)}</h5>' if condition else '')
                      + (build / diagram["art"]).read_text(encoding="utf-8")
                      + f'<figcaption>{escape(e["stack_effect"]["scope"])}</figcaption></figure>')
        if "entry_transition" in e:
            transition = e["entry_transition"]
            stack += '<h5>Numeric entry transitions</h5><p class="pending">' + escape(transition["status"]) + '</p>'
            stack += '<table><thead><tr><th>Incoming</th><th>Guard</th><th>Next</th><th>Stack</th><th>Action</th></tr></thead><tbody>'
            for case in transition["cases"]:
                stack += '<tr>' + ''.join('<td>' + escape(case.get(key, "always").replace("_", " ")) + '</td>'
                                          for key in ("when", "guard", "next", "stack", "action")) + '</tr>'
            stack += '</tbody></table>'
        semantics = '<p class="pending">Operational semantics: pending specification.</p>'
        if "semantics" in e:
            definition = e["semantics"]
            semantics = (f'<section class="operation-semantics"><h5>Operational semantics</h5>'
                         f'<p>{escape(definition["summary"])}</p>'
                         f'<p class="pending">{escape(definition["scope"])}; '
                         f'{escape(definition["status"])}.</p></section>')
        effects = '<p class="pending">Architectural side effects: pending specification.</p>'
        if "side_effects" in e:
            d = e["side_effects"]
            effects = '<h5>Architectural side effects</h5><dl class="instruction-properties">' + ''.join(
                f'<dt>{label}</dt><dd>{escape(d[key].replace("_", " "))}</dd>'
                for key, label in (("last_x", "LAST X"), ("stack_lift", "Stack lift"),
                                   ("storage", "Storage registers"), ("mode", "Operating mode"), ("program_counter", "Program counter"), ("flags", "Flags"), ("status", "Status")) if key in d) + '</dl>'
        exceptions = '<h5>Exceptional conditions</h5>'
        exceptions += ''.join(f'<p>{escape(item)}</p>' for item in e.get("exceptions", []))
        exceptions += '<p class="pending">Complete exception behavior: pending specification.</p>'
        sections.append(f'''<article class="instruction-entry" id="instruction-{variant}">
<h4><code>{syntax}</code> <a class="entry-link" href="#instruction-{variant}" aria-label="Link to {variant}">#</a></h4><p class="operation">{variant} / {category}</p>
{art}<dl class="instruction-properties"><dt>Rust identity</dt><dd><code>{variant}</code></dd>
<dt>Operands</dt><dd>{operands}</dd><dt>Programmable</dt><dd>{"Yes" if e["programmable"] else "No"}</dd>
<dt>Status</dt><dd>{escape(e["status"])}</dd><dt>Canonical forms</dt><dd>{len(e["forms"])}</dd></dl>
{semantics}
{stack}
{effects}
{exceptions}
<p class="pending">Programming examples: pending specification.</p>
</article>''')
    return ''.join(sections)


def render_index(entries):
    """Index canonical forms without duplicating reference entries."""
    categories = sorted({e["category"] for e in entries})
    options = ''.join(f'<option value="{escape(c)}">{escape(c.replace("_", " "))}</option>'
                      for c in categories)
    rows = []
    for e in sorted(entries, key=lambda e: (e["syntax"].casefold(), e["variant"])):
        search = " ".join([e["syntax"], e["variant"], e["category"].replace("_", " ")]
                          + [f["instruction"] for f in e["forms"]])
        rows.append(f'<li data-category="{escape(e["category"])}" data-search="{escape(search)}">'
                    f'<a href="#instruction-{escape(e["variant"])}"><code>{escape(e["syntax"])}</code></a>'
                    f'<span>{escape(e["variant"])} / {escape(e["category"].replace("_", " "))}</span></li>')
    return f'''<section class="instruction-index" id="instruction-index">
<h3>Alphabetical instruction index</h3>
<div class="index-controls" hidden>
<label>Search instructions<input id="instruction-query" type="search" placeholder="e.g. STO + .5, SIN, Recall" autocomplete="off"></label>
<label>Functional category<select id="instruction-category"><option value="">All categories</option>{options}</select></label>
</div><p id="instruction-count" role="status">{len(entries)} instructions</p>
<ul id="instruction-results">{''.join(rows)}</ul></section>'''


INDEX_SCRIPT = """<script>
(() => {
  const query = document.getElementById('instruction-query');
  const category = document.getElementById('instruction-category');
  const rows = Array.from(document.querySelectorAll('#instruction-results li'));
  const count = document.getElementById('instruction-count');
  if (!query || !category || !count) return;
  function update() {
    const terms = query.value.trim().toLowerCase().split(/\\s+/).filter(Boolean);
    let visible = 0;
    for (const row of rows) {
      const match = (!category.value || row.dataset.category === category.value)
        && terms.every(term => row.dataset.search.toLowerCase().includes(term));
      row.hidden = !match;
      if (match) visible++;
    }
    count.textContent = `${visible} of ${rows.length} instructions`;
  }
  query.addEventListener('input', update);
  category.addEventListener('change', update);
  document.querySelector('.index-controls').hidden = false;
  update();
})();
</script>"""
