# hp15c-isa

Instruction Set Architecture for the iQ-15C numerical virtual machine.

## Purpose

This repository defines the machine-readable instruction set architecture
for a portable, register-augmented, stack-based numerical virtual machine
derived from the Hewlett-Packard HP-15C scientific calculator.

## Architectural principles

- Preserve original HP-15C computational semantics.
- Preserve historical keyboard and native program representations.
- Separate instruction identity from textual and physical representations.
- Define canonical, ASCII assembly syntax.
- Maintain a single authoritative machine-readable specification.
- Generate implementation types and reference documentation.
- Keep the architecture independent of any execution engine.
- Explicitly version architectural changes.

## Scope

This repository owns:

- Semantic instruction definitions.
- Typed instruction operands.
- Canonical instruction parsing and formatting.
- Historical keyboard mappings.
- Historical instruction encodings.
- Architecture reference documentation.

Execution, numerical arithmetic, machine state, program optimization,
and numeric literal expansion belong to downstream implementations.

## Status

Under initial development. The instruction set specification is not
yet frozen.

## License

Licensed under the MIT License. See [LICENSE](LICENSE)
for details.
