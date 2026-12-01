# DB Kernel Beta checkpoint

This experimental process serves a Project-bound private SQL socket. It is not
selected by Current Studio. Start it only with a disposable database, socket
folder, and write grant. It accepts a limited inline Run and Page through the C59 `/database` envelope.
Production admission and full Workbench operations are not implemented.

The executable takes five positional arguments: database path, socket path,
Project instance ID, private grant file, and DuckPGQ extension directory. The
grant file and socket directory must be owned by the process user and deny
access to group and other users. The socket must not already exist. The checkpoint database must be a direct
child of that same private directory.

Build against DuckDB 2.0.0 with Rust 1.100.1. Set `DUCKDB_LIB_DIR` to a
compatible shared library and `CARGO_TARGET_DIR` to private build storage.
Run `cargo build --locked` and `cargo test --locked` with
`ANECHOIC_DUCKPGQ_EXTENSION_DIRECTORY` set. Set the platform's dynamic-library
search path for the library. To run the separate-process test, set
`DB_KERNEL_BETA_BINARY` and `PYTHONPATH` to the Studio layer, then run
`python3 -m unittest discover -s tests -v`.

The checkpoint handles null, booleans, ordinary integer and floating-point
values, and strings. Unsupported result and parameter types return errors.
It does not yet implement full SQL type parity, Manifest or Model admission,
retained Result refresh and pins, all paging options and exports, generation
publication, Graph parity, all C59 operations, startup integration, or release
selection. It keeps its Result registry only while the process runs; cleanup
of orphaned Result tables after an interrupted process is not implemented. Do not use it for a
live Project. Read transactions pin snapshots only for their own request.

Run and Page currently support inline JSON matrix or TOON delivery only.
Grid, cursor selection, saved Runs and file or CSV delivery return an error.
Results expire after one hour; configurable TTL and View pins are not yet
implemented. A queued log attempt is made before a successful Run is returned.
