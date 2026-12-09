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

The iQ-15C engine program parser uses semicolons for comments, for example `ADD ; Add the two operands`. Comments are removed before canonical instruction parsing. The ISA single-instruction parser does not accept comments. A complete source-file grammar, including directives and numeric literals, remains outside the scope of the ISA.

== Program representation

A portable program is an ordered sequence of typed instructions. Canonical text supports inspection and interchange. Native HP-15C listings and binary encodings are separate representations requiring explicit translation. Program addresses and labels must not be conflated.

=== Label definitions and package validity

Native HP-15C program memory permits repeated definitions of the same label. Symbolic label resolution searches forward from the current program position and wraps around program memory as necessary. The HP-15C Owner's Handbook, sections 6 and 7, describes this behavior and recommends avoiding identical program labels.

CPM imposes a stronger authoring requirement: each label identifier shall be defined at most once within an individual package program image. This requirement applies to private and exported labels alike, whether the package is relocatable or non-relocatable. An exported label shall have exactly one definition. Repeated references to a label are permitted.

Duplicate label definitions shall be rejected during package validation. Identical label identifiers in independently authored packages are not duplicate definitions within an image; their allocation and any necessary relocation belong to the linker, subject to native resource constraints.

This is a CPM package invariant, not an ISA syntax or machine invariant. Native keyboard programming and direct construction and installation of typed instruction sequences outside CPM retain original HP-15C label semantics. Authors using those interfaces are responsible for position-dependent label resolution.

=== Intentional fall-through

A program image may contain multiple routines and entry points. For example, the ordered sequence LBL A, SQR, LBL B, SQRT, LBL C, ABS, RTN provides three entry points sharing a common suffix. Entry at A executes SQR, SQRT and ABS; entry at B executes SQRT and ABS; entry at C executes ABS. No additional subroutine call is required. This is legitimate native programming, not an error to be corrected by a linker.

=== Program image composition and boundary preservation

The following requirements apply to iQ-15C computational package management (CPM), not to ordinary native program editing. Independently authored program images are presumed not to coordinate sequential execution across their boundaries. A dependency relationship does not imply physical adjacency, ordering or permission for cross-image fall-through.

- CPM shall materialize a native RTN at each displaced automatic end-of-program-memory boundary when concatenating independent images.
- CPM shall likewise preserve the displaced boundary of nonempty resident program memory when installing a nonempty linked image.
- CPM shall preserve authored instructions and sequential execution within an image. Labels, exported symbols and inferred routine boundaries shall not cause return insertion.
- Authors wishing to coordinate fall-through between routines or logically distinct programs shall express them in a single program image.
- Materialized returns shall be included in native program memory accounting and installed atomically with the linked instructions. The final image retains the native automatic RTN.

For example, independently authored images LBL A, SQR and LBL B, SQRT are linked as LBL A, SQR, RTN, LBL B, SQRT. Entry at A cannot fall through into B. If A is invoked by GSB, the materialized RTN returns to its caller rather than stopping execution unconditionally.

The boundary return is inserted even when the preceding image ends with an explicit RTN: a conditional instruction may skip the authored return. This policy does not establish equivalence for otherwise undefined or unverified end-of-memory behavior, nor does it resolve unrelated address or label relocation constraints.

Separate-fragment composition contracts and semantics-preserving boundary optimizations are deferred. No runtime package boundary is introduced into the native execution engine.

== Calling conventions

Subroutines communicate through the operational stack and explicitly addressed storage. Callers and callees must agree on inputs, outputs and modified state. There is no general-purpose automatic local-variable frame. A subroutine call saves a continuation address separately from the operational stack. RTN resumes execution at that continuation when a saved return address is available.

#figure(image("../figures/subroutine-call.svg", width: 100%), caption: [Subroutine call and return.])

Nested calls save independent continuation addresses in last-in, first-out order. The diagram shows two nested calls, not the maximum supported depth. Return-stack overflow and return without a saved address are separate execution conditions.

#figure(image("../figures/nested-returns.svg", width: 100%), caption: [Logical return stack during nested calls.])

=== Worked example: square a value

A caller executes `GSB A` with X equal to 3. The subroutine is `LBL A`, `ENTER`, `MUL`, `RTN`. ENTER duplicates X into Y; MUL consumes the two operands and leaves 9 in X. LAST X records the previous X value of 3. The initial values of T, Z, Y and LAST X are chosen as zero for this example. The caller must arrange its continuation so that execution does not inadvertently fall through into the subroutine body.

#figure(image("../figures/subroutine-stack-trace.svg", width: 100%), caption: [Worked scalar stack trace. Blue cells indicate changed values.])

The trace shows architectural values rather than native program addresses or storage bytes. It is a worked mathematical example, not a hardware conformance measurement.

 Numerical subroutines used by SOLVE and INTEGRATE receive trial arguments through the stack and return a function value in X.

== Computational interfaces

The public ISA crate provides instruction identities, operand types and canonical parsing and formatting. Execution belongs to the computational engine. Host integration should expose architectural state and execution results without requiring the user interface to implement numerical semantics. Concrete execution interfaces remain to be defined during engine integration.

== Computational package interoperability

Computational packages should identify their source, required ISA version, program instructions, expected inputs and outputs, and independently checked test cases. A package must distinguish historical instructions from extensions. The final package schema and interoperability guarantees remain open.
