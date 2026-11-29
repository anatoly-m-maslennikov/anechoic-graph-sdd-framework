# C61 Rust source capture

This helper reads selected sources, extracts dependency occurrences and
Python forwarding facts, and writes them to a private DuckDB file.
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

Build the helper and bridge from the same checkout. Set
`ANECHOIC_C61_CAPTURE_BIN` to the absolute executable path in trusted
runtime configuration. On Python 3.14, C61 uses it for changed sources
and reuses facts for stable files. The host handles Python compatibility
cases and reports file read failures. A helper process failure fails
capture. Generation admission still requires the C61 stability check.

The native grammars cover Bash, C++, C#, Go, HCL, Java, PHP, and Rust.
They report syntax errors and emit static dependency facts. C61 resolves
local targets from the selected inventory. It can also use direct Cargo
dependencies, Go module requirements, and Terraform module sources.

Bash relative file operands use the script directory and Project root
as candidates. C++ named modules support simple identifiers. Java
build-system dependencies, C# assembly references, and resolver options
that require execution are still outside this pass.

## Staging protocol

Pass the Project root and a new DuckDB filename as arguments. Send one
JSON pair with the relative path and language per line on stdin. The
helper accepts a JSON path string for Python. For each accepted source,
it writes a status to `sources`, ordered facts to `sites`, and ordered
forwarding facts to `forwarded`. Omitted paths go to the host scan.
The bridge opens staging after a successful exit and rechecks the source
signature before using staged facts.

Source reads are capped at 4 MiB. The three appenders flush after 2,048
combined rows. The helper limits DuckDB to 128 MB and one thread. C61
removes private staging after capture.
