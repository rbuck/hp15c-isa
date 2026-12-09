= Architectural Foundations

#include "preamble.typ"

== Architectural philosophy

The ISA specifies observable numerical behavior, not the historical processor or firmware. Compatibility with native HP-15C programs takes precedence over implementation convenience. Extensions must be distinguished from the historical instruction vocabulary. The computational engine, keyboard profile, assembler and presentation layer have separate responsibilities. The machine-readable catalog is the source of instruction identities and operand domains; generated interfaces and reference tables must agree with it.

#figure(image("../figures/architecture.svg", width: 100%), caption: [Instruction representation and execution.])

== Computational model

The machine evaluates Reverse Polish Notation using four operational registers, T, Z, Y and X. Instructions obtain implicit operands from the stack and explicit operands from the instruction stream. Addressable storage, flags, operating modes and program control state supplement the stack. Complex values and matrix descriptors extend the numerical model without introducing an unbounded operand stack. Execution is a transition from one architectural state to another.

== Definitions of Terms

- *Instruction:* a typed operation with any required explicit operands.
- *Mnemonic:* the canonical textual spelling of an instruction.
- *Physical key:* an input control identified by the keyboard profile.
- *Keycode:* a historical displayed program listing code, distinct from a native storage encoding.
- *Descriptor:* a reference to a named matrix rather than a copy of its elements.
- *Provisional:* specified behavior that has not yet satisfied historical conformance requirements.

=== Program execution

- *Label:* a named instruction location used as a control-flow target or entry point; encountering its definition during sequential execution does not alter control flow.
- *Entry point:* a location at which execution may be initiated or to which control may be transferred.
- *Routine:* a sequence of instructions, potentially identified by a label.
- *Subroutine:* a routine invoked with a saved return continuation.
- *Fall-through:* sequential execution continuing into subsequent instructions without an explicit control transfer, including across label definitions.
- *Automatic RTN:* the native return provided at the end of occupied program memory, without an explicitly stored RTN instruction.
- *Program image:* an independently authored native instruction sequence, potentially containing multiple routines and entry points.
- *Program set:* an explicitly ordered collection of coordinated program images. In the current CPM model, a set requiring cross-routine fall-through shall be authored as a single program image; separately distributed fragment composition is deferred.

=== Package management and linking

- *Computational package management (CPM):* the facilities for acquiring, resolving, linking and installing computational packages.
- *Package:* a versioned unit of distribution.
- *Dependency:* a package requirement declared by another package; it does not imply physical adjacency or permission for fall-through.
- *Package closure:* a primary package and all its transitive dependencies, resolved to concrete package versions.
- *Symbol:* a named definition or reference used to identify a linkable entry point.
- *Exported symbol:* a named entry point made available to other packages.
- *Imported symbol:* a reference to an entry point exported by another package.
- *Relocation:* adjustment of an instruction operand during linking to reflect its resolved destination or resource assignment.
- *Linked image:* the resulting native instruction sequence produced by linking program images, including any materialized boundary returns.
- *Resident program memory:* the native instruction sequence currently stored in the calculator.
- *Materialized RTN:* an explicitly stored native RTN inserted to preserve a displaced automatic return boundary.


== Scope

The specification covers numerical operations, storage, program execution and historical keyboard mappings. It does not prescribe a user interface, host operating system, implementation language or physical processor. Native encoding verification and numerical conformance remain incomplete. The draft is an implementation contract subject to revision as evidence becomes available.
