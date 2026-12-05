# DB Kernel Beta

The server owns one live DuckDB file per Project. It serves authorized readers
and writers against that file over a private Unix socket. Owner configuration
can provision a database without replacing an existing file and can start
independent Project databases in one process.

Each Project has a private grant file and socket. C45 read grants admit Check,
Run, Page, and Result controls. C111 select grants admit the lifecycle catalog
and exact Atom-path reads. A separate write grant admits SQL batches with DDL
and data changes. The Python producer uses its own Project-bound session for
transactions and projection SQL.

Result IDs are process-local. Set `C115_RESULT_TTL_SECONDS` to change their
lifetime from the default one hour. Query history uses DuckDB’s built-in
`duckdb_logs` view for the life of the Project database instance.

Use the pinned Rust toolchain in `rust-toolchain.toml` and DuckDB 2.0.0. Set
`DUCKDB_LIB_DIR` to the compatible shared library and `CARGO_TARGET_DIR` to
private build storage. Run `cargo check --locked` and focused `cargo test
--locked` checks. Native query tests also require the DuckPGQ extension.

The process control in `tests/test_multi_database.py` checks two databases in
one process. Set `C115_TEST_BINARY`, `C115_TEST_GENERATION`, and
`C115_TEST_EXTENSION_DIRECTORY` to the built binary and owned test assets.
