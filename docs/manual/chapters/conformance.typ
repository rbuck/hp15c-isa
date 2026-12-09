= Conformance and Appendices

== Architectural conformance

Architectural conformance requires agreement with specified instruction identities, operand domains and observable state transitions. Structural catalog validation is necessary but does not establish numerical or historical correctness. Unresolved transformations must be tracked explicitly.

== Historical compatibility requirements

Historical compatibility requires native program behavior, keyboard interpretation, storage constraints, control flow and numerical results to agree with the HP-15C within established tolerances. Documentation, published program fixtures and physical calculator observations provide complementary evidence. Historical encoding verification remains outstanding.

=== Program execution and composition

Native execution conformance shall cover sequential execution across labels, GTO without a saved continuation, GSB with a saved continuation, explicit RTN and automatic RTN both with and without a pending caller.

CPM integration conformance shall additionally cover intentional internal fall-through, isolation of independent images, preservation of authored returns, conditional skips over authored returns, subroutine returns at materialized boundaries, installation into nonempty resident memory, successive installations, exact capacity accounting and rejection without mutation when capacity is insufficient. These are integration requirements, not restrictions on native program editing.

=== Label definition conformance

Native execution conformance shall cover duplicate label definitions, forward label search and wraparound. CPM package validation shall accept unique definitions and repeated references, reject duplicate private and exported definitions in both relocatable and non-relocatable packages, and retain rejection of undefined exports. Linker conformance shall cover independent packages using identical original label identifiers with valid resource allocation and relocation. CPM validation shall not restrict native program editing or direct installation outside CPM.

== Numerical accuracy and tolerances

Numerical tests should distinguish exact decimal operations from approximate transcendental and iterative operations. Expected values should be independently established. Tolerances must be justified per operation and precision; no universal tolerance is asserted by this draft.

== Alphabetical instruction index

The HTML edition provides a searchable alphabetical instruction index linked to the generated reference entries. The PDF edition provides the generated instruction reference; a dedicated alphabetical page index remains outstanding.

== Functional instruction index

The HTML instruction index can be filtered by functional category. Categories describe instruction families rather than native opcode ranges. A dedicated grouped PDF index remains outstanding.

== Physical keyboard mappings

The historical keyboard profile and generated instruction entries supply the current mappings. Context-dependent USER mappings remain outstanding.

== Native instruction encoding tables

Native encoding tables remain incomplete. Displayed keycodes, instruction lengths and stored bytes must be verified separately before claiming binary interoperability.

#figure(image("../figures/native-program-stream.svg", width: 100%), caption: [Schematic native instruction boundaries; no byte values or lengths are asserted.])

For each verified native form, record the canonical instruction, historical listing code, native byte sequence, byte length, applicable context and evidence source. Unknown encodings must remain unknown rather than being inferred from physical key positions. Round-trip tests should compare native bytes after decoding and re-encoding, independently of semantic execution tests.

== Architectural revision history

The current draft establishes the typed instruction catalog, canonical assembly vocabulary, historical keyboard profile and provisional computational semantics. Subsequent revisions will reconcile engine implementation and conformance evidence before a stable ISA release.

== Provisional specification status

This edition is an architectural draft, not a frozen ISA 1.0 specification. The typed instruction catalog, canonical vocabulary, keyboard profile and reference documentation establish the baseline for engine integration. Structural completeness does not imply verified execution semantics.

The following work remains before a stable release:

- Integrate the public ISA crate into the private engine and exercise typed instruction dispatch.
- Resolve outstanding state transformations using implementation and conformance evidence.
- Verify numerical behavior, exceptional conditions, complex and matrix operations, and iterative operations against independent references.
- Complete context-dependent keyboard mappings and verify native instruction encodings separately from displayed keycodes.
- Reconcile the catalog, generated code and manual with the resulting evidence.
- Complete PDF indexes and review both publication formats for layout and cross-reference consistency.

Hardware-dependent verification is not a prerequisite for beginning engine integration. Unverified behavior must remain explicitly provisional. A stable release requires a separate review of the remaining compatibility claims.
