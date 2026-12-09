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

## Release workflow

The shared package version is in the root `Cargo.toml` under
`[workspace.package]`. Update it deliberately, refresh `Cargo.lock` (for example
with `cargo check --workspace`), review the changes and complete verification.
Build and test the release profile, then commit and push the version change.
Once the remote and release branch are established, create an annotated tag
matching the committed version. For example, if releasing version 0.1.0:

```sh
   VERSION=0.1.0
   git push
   git tag -a "v$VERSION" -m "hp15c ISA $VERSION"
   git push origin "v$VERSION"
```

Do not reuse or move a published tag. These commands do not publish crates to
crates.io. GitHub release automation and distribution policy are not yet
established by this document.
