# Rust Atom capture

Run this command against an explicit Project and a new output directory.
The binary watches the sources in Rust, reads and parses Markdown carriers,
and stages rows through Rust's DuckDB appender. Each source path has one
result in either `parsed_files` or `failed_files`. Failed rows have an
error code and a digest when the file could be read. Different paths in
`parsed_files` can have the same Atom ID.

Build with the pinned Rust toolchain and DuckDB 2.0.0. Set the limits while
compiling. Changing either value recompiles the binary. The defaults are
256 rows and 67,108,864 input bytes. Rust flushes before the next row would
exceed either limit. An input too large for one batch gets a diagnostic row.
These bounds apply to staging input. Measure DuckDB's working memory
separately.

```sh
ANECHOIC_INGEST_BATCH_ROWS=256 ANECHOIC_INGEST_BATCH_BYTES=67108864 \
  cargo run --locked --release -- \
    /path/to/project _anechoic_project PROJECT_MANIFEST.md /tmp/atom-stage
```

Add `--watch` to keep staging changes in the same output file. The watcher
falls back to Rust polling if the native backend cannot start. The output
directory must be outside the Project and must not already exist. The
database is `atom-stage/capture.duckdb`.

The DuckDB Rust bindings can download the pinned shared library or use
`DUCKDB_LIB_DIR`. When running the compiled binary directly, make that
library available through the system loader. The binary uses its compiled
limits regardless of environment variables set at launch.

```sh
cargo fmt --check
cargo clippy --locked --all-targets -- -D warnings
cargo test --locked --all-targets
```

This staging command is a standalone integration trial. Its YAML parser
preserves the header and body and extracts native identity, Status, and
Version. Production Model admission and cross-Atom checks occur downstream.

The main libraries are `notify` 9.0.0 (CC0-1.0), `saphyr-parser` 0.4.0
(MIT or Apache-2.0), and `duckdb` 1.20000.2 (MIT). Cargo pins them and
their dependencies in the lockfile.
