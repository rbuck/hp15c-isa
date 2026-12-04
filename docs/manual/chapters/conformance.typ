= Conformance and Appendices

== Architectural conformance

Architectural conformance requires agreement with specified instruction identities, operand domains and observable state transitions. Structural catalog validation is necessary but does not establish numerical or historical correctness. Unresolved transformations must be tracked explicitly.

== Historical compatibility requirements

Historical compatibility requires native program behavior, keyboard interpretation, storage constraints, control flow and numerical results to agree with the HP-15C within established tolerances. Documentation, published program fixtures and physical calculator observations provide complementary evidence. Historical encoding verification remains outstanding.

== Numerical accuracy and tolerances

Numerical tests should distinguish exact decimal operations from approximate transcendental and iterative operations. Expected values should be independently established. Tolerances must be justified per operation and precision; no universal tolerance is asserted by this draft.

== Alphabetical instruction index

The generated instruction reference supplies the current canonical vocabulary. A dedicated alphabetical index remains to be generated.

== Functional instruction index

The catalog assigns instructions to functional categories. A dedicated grouped index remains to be generated.

== Physical keyboard mappings

The historical keyboard profile and generated instruction entries supply the current mappings. Context-dependent USER mappings remain outstanding.

== Native instruction encoding tables

Native encoding tables remain incomplete. Displayed keycodes, instruction lengths and stored bytes must be verified separately before claiming binary interoperability.

== Architectural revision history

The current draft establishes the typed instruction catalog, canonical assembly vocabulary, historical keyboard profile and provisional computational semantics. Subsequent revisions will reconcile engine implementation and conformance evidence before a stable ISA release.
