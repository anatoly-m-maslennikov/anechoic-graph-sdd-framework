# DB Kernel Beta

The server opens owner-selected DuckDB databases read-only and serves scoped
queries over private Unix sockets. An owner configuration can create a database
at an explicitly supplied path without replacing an existing file. It can serve
multiple independent databases in one process.

Each database has a private grant file and socket. C45 grants admit Check, Run,
Page, pin, unpin, and drop. C111 select grants admit the lifecycle catalog and
exact Atom-path read routes. The latter remain until their Python replacements
are connected. Publication and Project mutation routes are refused.

The server stores retained Results and query-local data in memory, separate from
the read-only Project database. Result IDs are process-local. Set
`C115_RESULT_TTL_SECONDS` to change their lifetime from the default one hour.

Use the pinned Rust toolchain in `rust-toolchain.toml` and DuckDB 2.0.0. Set
`DUCKDB_LIB_DIR` to the compatible shared library and `CARGO_TARGET_DIR` to
private build storage. Run `cargo check --locked` and focused `cargo test
--locked` checks. Native query tests also require the DuckPGQ extension.

The process control in `tests/test_multi_database.py` checks two databases in
one process. Set `C115_TEST_BINARY`, `C115_TEST_GENERATION`, and
`C115_TEST_EXTENSION_DIRECTORY` to the built binary and owned test assets.
