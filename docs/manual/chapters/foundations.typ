= Architectural Foundations

#include "preamble.typ"

== Architectural philosophy

The ISA specifies observable numerical behavior, not the historical processor or firmware. Compatibility with native HP-15C programs takes precedence over implementation convenience. Extensions must be distinguished from the historical instruction vocabulary. The computational engine, keyboard profile, assembler and presentation layer have separate responsibilities. The machine-readable catalog is the source of instruction identities and operand domains; generated interfaces and reference tables must agree with it.

#figure(image("../figures/architecture.svg", width: 100%), caption: [Instruction representation and execution.])

== Computational model

The machine evaluates Reverse Polish Notation using four operational registers, T, Z, Y and X. Instructions obtain implicit operands from the stack and explicit operands from the instruction stream. Addressable storage, flags, operating modes and program control state supplement the stack. Complex values and matrix descriptors extend the numerical model without introducing an unbounded operand stack. Execution is a transition from one architectural state to another.

== Terminology

- Instruction: a typed operation with any required explicit operands.
- Mnemonic: the canonical textual spelling of an instruction.
- Physical key: an input control identified by the keyboard profile.
- Keycode: a historical displayed program listing code, distinct from a native storage encoding.
- Descriptor: a reference to a named matrix rather than a copy of its elements.
- Provisional: specified behavior that has not yet satisfied historical conformance requirements.

== Scope

The specification covers numerical operations, storage, program execution and historical keyboard mappings. It does not prescribe a user interface, host operating system, implementation language or physical processor. Native encoding verification and numerical conformance remain incomplete. The draft is an implementation contract subject to revision as evidence becomes available.
