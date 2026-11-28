# C61 Rust source capture

This helper reads selected Python sources, extracts import occurrences
and direct forwarding facts, and writes them to a private DuckDB file.
C61 still selects paths, resolves imports, and checks source stability.
C59 publishes the complete Realization Graph.

## Build and test

Use the pinned toolchain and lockfile on Linux or macOS. The helper and
the Workbench use DuckDB 2.0.0. Set the library search path for a local
binary that uses the downloaded DuckDB library.

```sh
export DUCKDB_DOWNLOAD_LIB=1
cargo fmt --check
cargo clippy --locked --release --all-targets -- -D warnings
cargo test --locked --release --all-targets
cargo build --locked --release
```

Set `ANECHOIC_C61_CAPTURE_BIN` to the absolute executable path from a
trusted runtime configuration. On Python 3.14, C61 uses it for changed
Python sources and reuses facts for stable files. The host parser handles
read failures, malformed sources, and compatibility cases. A helper
process failure fails capture. Generation admission still requires the
C61 stability check to pass.

## Staging protocol

Pass the Project root and a new DuckDB filename as arguments. Send one
JSON-encoded relative path per line on stdin. For each accepted source,
the helper writes a row to `sources`, ordered occurrences to `sites`,
and ordered forwarding facts to `forwarded`. Omitted paths go to the
host parser. The bridge opens staging only after a successful exit and
rechecks the source signature before using any staged facts.

Source reads are capped at 4 MiB. The three appenders flush after 2,048
combined rows. The helper limits DuckDB to 128 MB and one thread. C61
removes private staging after capture.
