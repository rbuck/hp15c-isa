= Instruction Set Reference

== Instruction reference conventions

Each reference entry identifies an instruction, its canonical mnemonic, operands, available keyboard mappings, operational semantics, stack effects, side effects and exceptional conditions. A stated scope limits the applicability of a transformation. Provisional and pending fields must not be interpreted as verified historical behavior.

== Canonical mnemonics

Canonical mnemonics use case-sensitive ASCII tokens. Operand domains distinguish forms such as STO 0 and STO A. Horizontal whitespace separates tokens; conditional comparisons use a comma followed by whitespace, as in TEQ X, 0. Numeric entry instructions include individual digits and the decimal point. A complete numeric literal is an assembler-level expansion, not a single native instruction.

== Physical keyboard sequences

The keyboard profile maps canonical instructions to ordered physical key identities. Shift keys and operand-selection keys are part of the sequence. A physical key sequence is not a native byte encoding. Some programmed USER matrix instructions require contextual decoding and do not yet have independent mappings.

== Instruction encodings

Three representations are distinct: the typed instruction, the historical displayed keycode and the native stored instruction bytes. Canonical text provides a portable representation independent of these encodings. Historical byte lengths and encoding tables remain provisional until verified against primary documentation and native listings. The following diagram separates input decoding, canonical parsing, displayed listings and native storage. The typed instruction is the shared semantic identity; its Rust representation is not a serialized native opcode.

#figure(image("../figures/instruction-representations.svg", width: 100%), caption: [Instruction representation boundaries.])

Physical key count, displayed keycode component count and native byte length are independent quantities. A verified mapping in one representation does not establish the others. Native decoding also requires the correct instruction boundaries and any applicable historical context.

== Operational semantics

Operational semantics describe successful execution within a stated scope. Scalar, complex and matrix operands can select different behavior for the same instruction. The catalog records these distinctions where specified. A scalar stack diagram must not be interpreted as a complete description of complex or matrix execution.

=== Labels, branches and returns

- LBL identifies a location in program memory. Sequential execution continues past it; it creates no scope, stack frame or execution boundary.
- GTO transfers control to its resolved destination without saving a continuation.
- GSB transfers control to its resolved destination and saves a continuation. GTO and GSB use the same label domain.
- RTN resumes a saved continuation or terminates execution if none remains. Reaching the automatic RTN at the end of occupied program memory has the same return semantics.

== Stack transformation diagrams

Stack diagrams show the four registers in T, Z, Y, X order before and after execution. Lowercase t, z, y and x denote original values. Blue cells identify changed destinations, including transfers; neutral cells identify preserved or unresolved destinations. Conditional transformations distinguish stack-lift states or other documented conditions. Imaginary components are shown separately where specified. LAST X effects are distinct from the operational stack.

== Architectural side effects

An instruction may affect LAST X, stack lift, storage, flags, modes, numeric entry or program control independently of its stack result. The reference records these effects separately. Pending effects are unresolved, not assertions that the state is preserved.

== Exceptional conditions

Exceptional conditions include invalid numerical domains, unavailable storage, invalid matrix dimensions or addressing, unresolved program labels and numerical workspace exhaustion. The individual instruction entries identify known conditions. Exact historical error numbers, precedence and state after failure remain subject to verification.

== Programming examples

For example, enter 3, execute ENTER, enter 4, and execute ADD to obtain 7 in X. To preserve the result in register zero, execute STO 0. A subsequent RCL 0 recalls the stored value according to the current stack-lift state. These examples illustrate canonical instruction composition rather than native byte encoding.
