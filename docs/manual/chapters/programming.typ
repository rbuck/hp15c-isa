= Programming and Integration

== Assembly language

Canonical assembly uses the instruction parser and formatter supplied by the public ISA crate. Programs use the .rpn convention. Operand types distinguish labels, registers, digits, display precision, flags, storage operators and matrix identities. Numeric literal expansion belongs to the assembler and must preserve numeric entry semantics.

Canonical instruction text is case-sensitive ASCII. Horizontal whitespace separates tokens; a single instruction cannot span multiple lines. The formatter emits the canonical spelling. The parser recognizes only forms defined by the catalog, not arbitrary combinations of mnemonic and operand.

#figure(image("../figures/assembly-syntax.svg", width: 100%), caption: [Schematic canonical instruction syntax.])

Digit entry uses a bare digit, and decimal point entry uses a bare period. Conditional tests use fixed tokens, for example `TEQ X, 0`. The comma belongs to the X token and is followed by whitespace. A decimal label such as `.2` is a single operand token, not a decimal point instruction followed by a digit.

#figure(image("../figures/operand-domains.svg", width: 100%), caption: [Typed operand domains and representative canonical instructions.])

The operand domain describes syntactic validity, not whether an operand is usable in the current machine state. For example, a syntactically valid register may not be allocated, and an indirect selector may resolve to an invalid target.

The same mnemonic can identify distinct typed instruction forms. A register operand and a matrix identity are different architectural types even when their instructions share a mnemonic. The parser resolves the complete token sequence against the catalog.

#figure(image("../figures/typed-dispatch.svg", width: 100%), caption: [Typed dispatch of overloaded storage instructions.])

The canonical text `STO USER A` identifies programmed sequential matrix access. The USER token is not an independent physical key in this instruction sequence. The keyboard profile must account for program entry context when translating this form.

The .rpn file convention does not yet define a complete source-file grammar for comments, directives or numeric literals. Those assembler-level conventions remain separate from the single-instruction parser.

== Program representation

A portable program is an ordered sequence of typed instructions. Canonical text supports inspection and interchange. Native HP-15C listings and binary encodings are separate representations requiring explicit translation. Program addresses and labels must not be conflated.

== Calling conventions

Subroutines communicate through the operational stack and explicitly addressed storage. Callers and callees must agree on inputs, outputs and modified state. There is no general-purpose automatic local-variable frame. Numerical subroutines used by SOLVE and INTEGRATE receive trial arguments through the stack and return a function value in X.

== Computational interfaces

The public ISA crate provides instruction identities, operand types and canonical parsing and formatting. Execution belongs to the computational engine. Host integration should expose architectural state and execution results without requiring the user interface to implement numerical semantics. Concrete execution interfaces remain to be defined during engine integration.

== Computational package interoperability

Computational packages should identify their source, required ISA version, program instructions, expected inputs and outputs, and independently checked test cases. A package must distinguish historical instructions from extensions. The final package schema and interoperability guarantees remain open.
