# AN-T-4101 Rust source capture trial

The trial used the Project source tree at `ed309d2517`, macOS ARM64,
Python 3.14.7, and DuckDB 2.0.0. It predates the Package Model changes
in this Epic. The Rust and Python lanes used the same input files and
published through the same C59 import tables and Workbench query owner.

## Source capture

The Python profile captured 1,856 sources in 8.67 s. Python parsing
and forwarding took 5.57 s, inventory took 1.36 s, and the web scanner
took 1.23 s. Stat signatures took 0.09 s. In the full Worker profile,
resolution took 0.73 s and row ordering took 0.21 s. State and code
analysis accounted for 32.05 s out of 49.65 s.

The parser trial used 1,698 Python files. Median parse time was 2.77 s
for CPython, 0.23 s for Ruff, and 1.89 s for RustPython. Ruff and
CPython accepted all files. RustPython rejected 103. This trial timed
AST parsing alone. It did not include extraction or DuckDB staging.

Three captures compared all source records, including locations,
forwarding, signatures, and status. The median was 7.82 s with Python
and 4.15 s with Rust. Source capture ran on the same machine as the
build checks. Filesystem cache state and load varied.

## Workbench SQL readiness

Full build ran the C69 Graph Worker with a minimal Structure and a
fresh Workbench database. Graph-only refresh kept a published Graph,
added one source, and invoked C69's graph-only build. Both timings
ended when the first Workbench SQL query returned the complete counts.
The run used the local QueryStore, with a separate packaged canary.

Values are medians of three trials for each lane. Ready rows/s uses
the combined row count of the six relations. The sampled process-tree
resource window also includes preparation and validation, including
the prior Graph setup for refresh. Disk reads are OS-attributed bytes
observed in sampled processes. The filesystem cache was warm.

| Workload | Measure | Python | Rust |
| --- | --- | ---: | ---: |
| Full | SQL-ready time, s | 67.36 | 56.37 |
| Full | Ready rows/s | 701 | 837 |
| Full | CPU, core-s | 48.57 | 41.84 |
| Full | Peak RAM, MiB | 522.91 | 600.11 |
| Full | Mean RAM, MiB | 267.23 | 362.05 |
| Full | Disk read, MiB | 121.62 | 198.08 |
| Graph-only refresh | SQL-ready time, s | 72.54 | 62.73 |
| Graph-only refresh | Ready rows/s | 651 | 752 |
| Graph-only refresh | CPU, core-s | 64.29 | 58.25 |
| Graph-only refresh | Peak RAM, MiB | 528.30 | 653.59 |
| Graph-only refresh | Mean RAM, MiB | 289.36 | 370.55 |
| Graph-only refresh | Disk read, MiB | 238.00 | 271.58 |

All full trials produced the same serialized Graph and the same
sorted rows for `import_nodes`, `module_imports`, `import_edges`,
`test_edges`, `tested_by_edges`, and `import_read_issues`. All refresh
trials matched each other after the added source. The full trials had
47,199 public rows. Refresh trials had 47,202.

## Packaged checks and decision

An ARM64 Linux overlay of the existing immutable Workbench test image
ran the Rust helper against a disposable Project. Eight SQL relations
and the property graph matched the baseline. The watcher kept the
previous complete Graph queryable after the helper was terminated.
The next source edit published successfully. Canaries covered rename,
delete, parse errors, dependency changes, and result rebuild.

Rust formatting, Clippy with warnings denied, layout checks, and
native tests passed. Cargo Audit reported the transitive unmaintained
`chrono` warning RUSTSEC-2026-0543. The legacy Workbench page-title
assertion failed on both images before running its SQL checks.

Keep the Rust helper opt-in. The trial improved median SQL-ready time
by 16% for full build and 14% for graph-only refresh. The process used
more RAM and had higher observed disk reads. This trial used no Lean
executable and did not cover a full packaged production Project.
