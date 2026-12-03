# Rust build storage

Keep reusable Rust build output and downloaded dependencies in `.anechoic_build/rust/`. Keep one-use files in `.anechoic_tmp/` and remove them after use. Keep source and required release evidence outside these directories.

The repository Cargo configuration provides the shared target directory. The project Rust scripts use `.anechoic_build/rust/cargo` as Cargo home unless the caller explicitly sets `CARGO_HOME`. Isolated qualification builds may select a separate target directory when their evidence requires it.

Cargo command-line options, environment variables and nested configuration can override the repository configuration. The Static check validates repository configuration; it does not prove the effective settings of an external invocation.
