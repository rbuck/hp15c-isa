# Contributing

## Development principles

- Keep changes small and independently testable.
- Preserve historical HP-15C compatibility.
- Maintain ASCII-only source files.
- Use Unicode escapes where presentation symbols are required.
- Do not introduce runtime dependencies without justification.
- Do not manually edit generated source files.
- Commit generated source alongside its specification changes.
- Document architectural changes explicitly.

## Build

```sh
cargo build
```

## Test

```sh
cargo test
```

## Format

```sh
cargo fmt --all
```

## Pre-commit verification

```sh
cargo fmt --all -- --check
cargo clippy --all-targets -- -D warnings
cargo test
git diff --check
```

All verification checks must pass before committing changes.
