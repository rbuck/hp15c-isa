#let catalog = json("build/catalog.json")
#set document(title: "iQ-15C Instruction Set Architecture")
#set page(paper: "us-letter", margin: 0.85in, numbering: none)
#set text(size: 11pt)
#set par(justify: true)

#align(center)[
  #v(1.5in)
  #text(size: 28pt, weight: "bold")[iQ-15C]
  #v(12pt)
  #text(size: 22pt)[Instruction Set Architecture]
  #v(8pt)
  #text(size: 16pt)[Architecture Reference Manual]
  #v(24pt)
  Version #catalog.isa.version

  #catalog.isa.status
]
#pagebreak()

#set page(numbering: "1", header: align(right, text(size: 9pt)[iQ-15C Architecture Reference Manual]))
#counter(page).update(1)
#outline(title: [Contents], depth: 2)
#pagebreak()
#set heading(numbering: "I.1.1")
#include "chapters/foundations.typ"
#pagebreak()
#include "chapters/machine.typ"
#pagebreak()
#include "chapters/reference.typ"

== Physical keyboard layout

#figure(image("build/images/keyboard.svg", width: 100%), caption: [Generated from the provisional physical keyboard catalog. Schematic, not a facsimile.])

== Specification inventory

This inventory describes the current catalog, not a claim of historical conformance.

#table(
  columns: (1fr, auto),
  table.header([Catalog], [Count]),
  [Instruction variants], [#catalog.instruction_count],
  [Physical keys], [#catalog.key_count],
  [Canonical keystroke mappings], [#catalog.mapping_count],
)

Historical keyboard status: #catalog.keyboard.status.

Historical keystroke status: #catalog.keystrokes.status.

== Instruction reference entries

One entry per instruction variant. Historical mappings are provisional; illustrated sequences are representative forms.

#for entry in catalog.instructions [
  #block(breakable: false)[
    #heading(level: 3, outlined: false, raw(entry.syntax))
    #entry.variant / #entry.category.replace("_", " ")
    #if entry.example != none [
      #image("build/" + entry.art, width: 0.7in * entry.example.keys.len())
      #linebreak()
      Example: #raw(entry.example.instruction)
    ]
    #table(columns: (auto, 1fr), stroke: none,
      [Rust identity], [#raw(entry.variant)],
      [Operands], [#if entry.operands.len() == 0 { "None" } else { entry.operands.join(", ") }],
      [Programmable], [#if entry.programmable { "Yes" } else { "No" }],
      [Status], [#entry.status],
      [Canonical forms], [#entry.forms.len()],
    )
    #if "semantics" in entry [
      *Operational semantics*

      #entry.semantics.summary

      #text(size: 9pt, entry.semantics.scope + "; " + entry.semantics.status + ".")
    ] else [
      _Operational semantics: pending specification._
    ]
    #if "stack_diagrams" in entry [
      #for diagram in entry.stack_diagrams [
        #if diagram.condition != "" [*Incoming #diagram.condition* #linebreak()]
        #image("build/" + diagram.art, width: 3.5in)
        #linebreak()
        #text(size: 9pt, entry.stack_effect.scope)
        #linebreak()
      ]
    ] else if "entry_transition" in entry [
      *Numeric entry transitions*

      #entry.entry_transition.status
      #table(columns: (auto, auto, auto, auto, 1fr),
        [Incoming], [Guard], [Next], [Stack], [Action],
        ..entry.entry_transition.cases.map(c => (c.when, c.at("guard", default: "always").replace("_", " "), c.next, c.stack.replace("_", " "), c.action)).flatten(),
      )
    ] else [
      _Stack effects: pending specification._
    ]
    #if "side_effects" in entry [
      *Architectural side effects*
      #table(columns: (auto, 1fr), stroke: none,
        [LAST X], [#entry.side_effects.last_x.replace("_", " ")],
        [Stack lift], [#entry.side_effects.stack_lift],
        [Storage registers], [#entry.side_effects.storage.replace("_", " ")],
        [Operating mode], [#entry.side_effects.at("mode", default: "pending")],
        [Program counter], [#entry.side_effects.at("program_counter", default: "pending").replace("_", " ")],
        [Flags], [#entry.side_effects.at("flags", default: "pending")],
        [Status], [#entry.side_effects.status],
      )
    ] else [
      _Architectural side effects: pending specification._
    ]
    *Exceptional conditions*
    #if "exceptions" in entry [
      #for condition in entry.exceptions [#condition #linebreak()]
    ]
    _Complete exception behavior and programming examples: pending specification._
  ]
]

#pagebreak()
#include "chapters/programming.typ"
#pagebreak()
#include "chapters/conformance.typ"
