= Machine Architecture

== Numerical representation

The historical numerical model uses decimal arithmetic with ten displayed significant digits. Internal working precision and rounding are distinct from display formatting. The engine must preserve the distinction between numerical values and their displayed representation. FIX, SCI and ENG select display formats; rounding instructions and numerical integration may depend on the selected precision. Exact intermediate rounding, exponent boundaries and exceptional results require conformance testing.

#figure(image("../figures/decimal-value.svg", width: 100%), caption: [Logical decimal value representation.])

The following examples use the same stored value. Display strings are schematic; they do not reproduce the exact LCD spacing or annunciators.

#figure(image("../figures/display-modes.svg", width: 100%), caption: [Comparison of FIX, SCI and ENG formatting.])

== Operational stack

The operational stack is ordered T, Z, Y, X from top to bottom in reference diagrams. X is the current operand; Y is the second operand for binary arithmetic. A typical binary operation replaces X with the result, moves Z into Y and T into Z, and retains T. Stack lift moves X into Y, Y into Z and Z into T, discarding the old T. Whether entry or recall lifts the stack depends on the stack-lift state. LAST X is separate from the four operational registers. Complex mode adds corresponding imaginary components; matrix descriptors may occupy stack positions. Instruction-specific transformations take precedence over these general rules.

#figure(image("../figures/stack-transitions.svg", width: 100%), caption: [Stack lift and binary-operation drop from the same initial state.])

Stack lift is a separate state from numeric entry. ENTER duplicates X and disables the next automatic lift; CLX clears X and also disables lift. A subsequent new entry or recall uses the incoming lift state.

#figure(image("../figures/stack-lift-state.svg", width: 100%), caption: [Effect of incoming stack-lift state on new entry or recall.])

#figure(image("../figures/complex-stack.svg", width: 100%), caption: [Corresponding real and imaginary stack components.])

== Storage architecture

Data registers are addressed directly or through the index register I. Register allocation shares finite memory with programs and numerical workspaces. The historical architecture uses seven-byte register units; exact allocation boundaries remain subject to verification. Complex mode requires additional storage. Five named matrices, A through E, hold real elements in shared memory. The provisional matrix specification defines one-based element addressing through R0 and R1, stack-addressed access, persistent result matrix selection and row-major sequential access. Matrix descriptors identify current matrix contents rather than duplicating them. Allocation and aliasing constraints are operation dependent.

#figure(image("../figures/shared-memory.svg", width: 100%), caption: [Conceptual shared allocation pool; regions are not drawn to scale.])

Direct operands identify a register explicitly. I denotes the index register itself, while (I) selects a target through its contents. The example uses an allocated numerical register; other index values and matrix descriptors require instruction-specific interpretation.

#figure(image("../figures/register-addressing.svg", width: 100%), caption: [Direct and indirect register recall with I equal to 3.])

#figure(image("../figures/matrix-addressing.svg", width: 100%), caption: [Matrix identity and one-based element addressing.])

== Execution state

Architectural state includes the operational stack, LAST X, storage registers, numeric entry state, stack-lift state, angular mode, display mode and precision, flags, complex mode, matrix state, program counter and return state. Numeric entry distinguishes inactive, mantissa and exponent phases. Keyboard prefix state belongs to input decoding rather than to a canonical instruction. Interactive USER mode and programmed USER matrix operations must be distinguished.

The numeric entry diagram summarizes the provisional entry transitions. Digit entry starts a mantissa or appends to the active field. CHS changes the sign of the active field; BSP edits the active field. Completing entry for a computational instruction returns the entry state to inactive.

#figure(image("../figures/numeric-entry.svg", width: 100%), caption: [Selected numeric entry transitions and guards.])

== Control flow

Programs consist of ordered typed instructions. Labels identify branch and subroutine targets. GTO transfers control; GSB establishes a return location; RTN returns from a subroutine. Conditional tests and loop-control operations may skip the next instruction. SOLVE and INTEGRATE invoke a labeled numerical subroutine repeatedly, supplying trial arguments through the stack. Their numerical algorithms and some side effects remain provisional.

#figure(image("../figures/conditional-execution.svg", width: 100%), caption: [Conditional execution and skipping one instruction.])

== Execution profiles

The historical HP-15C profile defines physical keys, legends, positions and key sequences. The core instruction vocabulary is independent of these presentation details. Interactive input and programmed execution may differ in error reporting and conditional behavior. Future execution profiles must explicitly identify extensions rather than silently alter historical semantics.
