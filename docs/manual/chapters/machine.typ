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

A complex value z = a + jb has real component a and imaginary component b. Its magnitude is the distance from the origin in the complex plane.

#figure(image("../figures/complex-plane.svg", width: 100%), caption: [Complex value in the Cartesian plane.])

== Storage architecture

Data registers are addressed directly or through the index register I. Register allocation shares finite memory with programs and numerical workspaces. The historical architecture uses seven-byte register units; exact allocation boundaries remain subject to verification. Complex mode requires additional storage. Five named matrices, A through E, hold real elements in shared memory. The provisional matrix specification defines one-based element addressing through R0 and R1, stack-addressed access, persistent result matrix selection and row-major sequential access. Matrix descriptors identify current matrix contents rather than duplicating them. Allocation and aliasing constraints are operation dependent.

#figure(image("../figures/shared-memory.svg", width: 100%), caption: [Conceptual shared allocation pool; regions are not drawn to scale.])

Direct operands identify a register explicitly. I denotes the index register itself, while (I) selects a target through its contents. The example uses an allocated numerical register; other index values and matrix descriptors require instruction-specific interpretation.

#figure(image("../figures/register-addressing.svg", width: 100%), caption: [Direct and indirect register recall with I equal to 3.])

#figure(image("../figures/matrix-addressing.svg", width: 100%), caption: [Matrix identity and one-based element addressing.])

Matrix multiplication combines rows of Y with columns of X. In this example both inputs are two by two; the designated result matrix R is distinct from both inputs.

#figure(image("../figures/matrix-product.svg", width: 100%), caption: [Worked matrix multiplication example.])

== Execution state

Architectural state includes the operational stack, LAST X, storage registers, numeric entry state, stack-lift state, angular mode, display mode and precision, flags, complex mode, matrix state, program counter and return state. Numeric entry distinguishes inactive, mantissa and exponent phases. Keyboard prefix state belongs to input decoding rather than to a canonical instruction. Interactive USER mode and programmed USER matrix operations must be distinguished.

The numeric entry diagram summarizes the provisional entry transitions. Digit entry starts a mantissa or appends to the active field. CHS changes the sign of the active field; BSP edits the active field. Completing entry for a computational instruction returns the entry state to inactive.

#figure(image("../figures/numeric-entry.svg", width: 100%), caption: [Selected numeric entry transitions and guards.])

== Control flow

Program memory is a continuous ordered instruction sequence. Labels identify branch and subroutine targets, not execution boundaries. Encountering LBL during sequential execution does not alter control flow. Execution may intentionally continue across any number of labels. GTO transfers control without saving a return location; GSB saves a continuation and transfers control to a label. RTN resumes the most recently saved continuation, or terminates program execution when no return address remains.

The end of occupied program memory provides an automatic RTN. This return is not an authored instruction and has the return semantics of RTN, rather than those of a resumable R/S stop. An explicit RTN may therefore be omitted at the end of an independently entered program. Appending instructions displaces this automatic boundary. These native rules are described in the HP-15C Owner's Handbook, under Program Boundaries and Subroutines.

Conditional tests and loop-control operations may skip the next instruction. SOLVE and INTEGRATE invoke a labeled numerical subroutine repeatedly, supplying trial arguments through the stack. Their numerical algorithms and some side effects remain provisional.

#figure(image("../figures/conditional-execution.svg", width: 100%), caption: [Conditional execution and skipping one instruction.])

SOLVE searches for a zero of a labeled real function. For example, initial estimates 1 and 2 bracket the positive root of x squared minus 2. The figure illustrates the mathematical problem, not the historical iteration sequence.

#figure(image("../figures/solve-root.svg", width: 100%), caption: [Root finding for a simple quadratic function.])

INTEGRATE approximates the definite integral of a labeled function over the limits supplied in Y and X. For x squared on the interval from 0 to 1, the exact mathematical integral is 1/3. The shaded region illustrates the integral, not a particular quadrature algorithm.

#figure(image("../figures/integrate-area.svg", width: 100%), caption: [Definite integral over a finite interval.])

== Execution profiles

The historical HP-15C profile defines physical keys, legends, positions and key sequences. The core instruction vocabulary is independent of these presentation details. Interactive input and programmed execution may differ in error reporting and conditional behavior. Future execution profiles must explicitly identify extensions rather than silently alter historical semantics.
