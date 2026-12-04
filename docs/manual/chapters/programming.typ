= Programming and Integration

== Assembly language

Canonical assembly uses the instruction parser and formatter supplied by the public ISA crate. Programs use the .rpn convention. Operand types distinguish labels, registers, digits, display precision, flags, storage operators and matrix identities. Numeric literal expansion belongs to the assembler and must preserve numeric entry semantics.

== Program representation

A portable program is an ordered sequence of typed instructions. Canonical text supports inspection and interchange. Native HP-15C listings and binary encodings are separate representations requiring explicit translation. Program addresses and labels must not be conflated.

== Calling conventions

Subroutines communicate through the operational stack and explicitly addressed storage. Callers and callees must agree on inputs, outputs and modified state. There is no general-purpose automatic local-variable frame. Numerical subroutines used by SOLVE and INTEGRATE receive trial arguments through the stack and return a function value in X.

== Computational interfaces

The public ISA crate provides instruction identities, operand types and canonical parsing and formatting. Execution belongs to the computational engine. Host integration should expose architectural state and execution results without requiring the user interface to implement numerical semantics. Concrete execution interfaces remain to be defined during engine integration.

== Computational package interoperability

Computational packages should identify their source, required ISA version, program instructions, expected inputs and outputs, and independently checked test cases. A package must distinguish historical instructions from extensions. The final package schema and interoperability guarantees remain open.
