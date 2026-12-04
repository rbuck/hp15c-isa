== Preamble

=== Purpose and Vision

The iQ-15C Instruction Set Architecture (ISA) defines a portable numerical computing architecture intended to support reproducible mathematical and scientific computation across mobile, desktop, and embedded computing environments.

Inspired by the computational architecture of the Hewlett-Packard HP-15C scientific calculator, the architecture preserves the fundamental simplicity of Reverse Polish Notation (RPN), stack-based computation, explicitly addressable storage, and programmable mathematical operations.

Its purpose, however, extends beyond the reproduction of a historical scientific calculator.

The long-term vision is to establish a lightweight, embeddable numerical virtual machine and associated software toolchain through which mathematical algorithms, scientific models, and computational methods can be independently developed, verified, optimized, distributed, and executed across heterogeneous computing platforms.

The architecture is intended to serve as a common computational foundation for both traditional programmable calculators and modern data-driven, computationally enabled applications.

=== Architectural Identity

The iQ-15C architecture defines a domain-specific, register-augmented, stack-based numerical virtual machine.

Unlike architectures that reproduce the instruction set of a particular physical processor, the iQ-15C ISA defines an abstract computational machine whose behavior is independent of the underlying processor, operating system, implementation language, and application presentation layer.

The architectural model comprises:

- A fixed-depth, four-level operational stack.
- Implicit stack-based arithmetic operands.
- Explicitly addressable numerical storage registers.
- A defined numerical representation and arithmetic model.
- Real and complex mathematical operations.
- Matrix and statistical operations.
- Conditional and unconditional control flow.
- Programmable subroutine execution.
- Architectural flags and operating modes.
- Defined exceptional conditions and error behavior.

Together, these facilities establish a compact computational environment capable of expressing substantial numerical algorithms through the composition of a relatively small instruction vocabulary.

The virtual machine implements the computational semantics of the calculator architecture rather than emulating its original physical processor or executing its historical firmware.

=== Distinction from General-Purpose Virtual Machines

General-purpose virtual machines, such as the Java Virtual Machine and WebAssembly, are designed to support broad classes of software and programming languages.

Their computational models accommodate application logic, general-purpose memory manipulation, complex data structures, and interaction with external execution environments.

The iQ-15C architecture deliberately adopts a narrower scope.

Its primary concern is numerical computation rather than general-purpose application execution. Its architectural facilities are selected to support mathematical expression evaluation, numerical algorithms, scientific modeling, and programmable calculation.

The architecture is distinguished by:

- A compact, mathematically oriented instruction set.
- Explicit numerical and rounding semantics.
- A fixed-depth operational stack.
- A limited and understandable architectural state.
- Human-readable computational programs.
- Independently verifiable instruction behavior.
- Historical scientific calculator compatibility.
- Independence from application-specific presentation and interaction.

General-purpose facilities such as networking, graphical rendering, file management, and user interface construction are intentionally outside the scope of the core instruction set.

These responsibilities belong to the host application.

This separation allows the computational architecture to remain focused, portable, and independently testable.

=== Computational Capabilities

The instruction set provides mathematical and programmatic primitives from which more sophisticated numerical methods may be constructed.

Representative computational domains include:

- Elementary and transcendental mathematics.
- Real and complex arithmetic.
- Linear algebra and matrix computation.
- Statistical analysis.
- Numerical integration.
- Numerical root finding.
- Interpolation and approximation.
- Iterative numerical methods.
- Differential equation solvers.
- Coordinate and physical unit transformations.
- Scientific and engineering models.

Not every computational method requires a dedicated instruction. More complex algorithms are expressed through the composition of existing instructions, storage operations, and programmable control flow.

This compositional approach is fundamental to the architecture. The instruction set provides computational primitives rather than an exhaustive collection of domain-specific algorithms.

=== Data-Driven Computational Applications

A principal objective of the architecture is to enable computational behavior to be separated from the applications that present and consume its results.

Traditional scientific applications frequently incorporate mathematical algorithms directly into application source code. Changes to computational models may consequently require modifications to the application itself.

The iQ-15C architecture is intended to support an alternative model in which computational algorithms are independently represented, packaged, and executed.

A computational package may describe:

- Mathematical models and algorithms.
- Input and output parameters.
- Physical units and domains of applicability.
- Scientific constants and supporting datasets.
- Model coefficients and calibration parameters.
- Executable instruction sequences.
- Numerical accuracy requirements.
- Scientific provenance and verification data.

Host applications may consume these packages through a defined computational interface without requiring knowledge of their internal mathematical implementation.

Potential applications include photography, engineering, astronomy, navigation, finance, environmental modeling, and other computationally intensive scientific disciplines.

The application provides the domain-specific user experience. The virtual machine provides the underlying computational execution environment.

=== Portability and Reproducibility

The architecture is designed to establish a computational contract independent of any particular implementation.

A conforming implementation shall execute supported instructions according to their specified architectural semantics, subject to the requirements and limitations of its declared execution profile.

The specification defines observable behavior, including:

- Numerical representation and precision.
- Arithmetic and rounding behavior.
- Operand stack transformations.
- Storage register effects.
- Control flow.
- Operating modes.
- Exceptional conditions.
- Instruction side effects.

Where numerical results depend upon approximation algorithms or implementation-defined tolerances, those requirements and limitations shall be explicitly documented.

The objective is to permit computational programs to be independently verified and executed across conforming implementations without relying upon undocumented characteristics of a particular host platform.

=== Execution Profiles and Historical Compatibility

The architecture originates in the computational model of the HP-15C scientific calculator.

Historical compatibility is an important architectural objective, particularly with respect to instruction semantics, numerical behavior, stack operation, and native program representation.

However, historical hardware limitations need not define the resource capabilities of every modern implementation.

The architecture distinguishes fundamental instruction semantics from execution profile characteristics, which may include:

- Available program memory.
- Available numerical storage.
- Supported addressing ranges.
- Subroutine nesting limits.
- Numerical precision.
- Instruction encoding.
- Execution resource limits.

A historical compatibility profile preserves the relevant characteristics of the original calculator architecture.

Future execution profiles may define additional computational resources or capabilities while preserving explicitly specified instruction semantics.

Differences between execution profiles shall be documented, and programs requiring particular profile capabilities shall declare those requirements.

=== Computational Toolchain

The instruction set is intended to provide the architectural foundation for a broader computational software toolchain.

The envisioned toolchain encompasses:

- Assemblers and disassemblers.
- Numerical program interpreters.
- Domain-specific compilers.
- Instruction and program optimizers.
- Static analysis and validation tools.
- Debuggers and execution profilers.
- Computational package development tools.
- Independent numerical verification frameworks.
- Application integration interfaces.

Higher-level mathematical representations may be translated into executable instruction sequences through specialized compilers.

Optimization tools may transform instruction sequences to improve execution efficiency or reduce resource consumption, provided that the required architectural and numerical behavior is preserved.

This approach allows the architecture to serve both directly authored RPN programs and computational programs generated from higher-level mathematical representations.

=== Architectural Specification and Governance

The instruction set specification constitutes the authoritative definition of the computational architecture.

Each instruction is defined through a consistent set of architectural properties, including its canonical mnemonic, operand requirements, operational semantics, numerical behavior, stack effects, storage effects, control-flow behavior, exceptional conditions, and applicable execution profiles.

Where applicable, instruction definitions also identify their corresponding historical calculator key sequences and native program encodings.

The machine-readable architectural specification provides a common foundation for execution engines, development tools, validation systems, and generated reference documentation.

Implementations and tools shall not independently redefine canonical instruction semantics.

Architectural changes shall be explicitly versioned and documented, with consideration given to compatibility, reproducibility, and the long-term preservation of computational programs.

=== Architectural Philosophy

The architecture is guided by the principles of simplicity, composability, portability, numerical integrity, and longevity.

A small, well-defined computational instruction set can provide the foundation for sophisticated mathematical software without requiring the complexity of a general-purpose application runtime.

By separating computational semantics from implementation technology and application presentation, the architecture seeks to preserve mathematical programs beyond the lifetime of any individual device, operating system, programming language, or application.

The scientific calculator represents the historical origin and a reference application of the architecture.

The enduring objective is a portable and independently specified foundation for numerical computation.
