# Rust Atom capture

Run this command against an explicit Project and a new output directory.
The binary watches the sources in Rust, reads and parses Markdown carriers,
and stages rows through Rust's DuckDB appender. Each source path has one
result in either `parsed_files` or `failed_files`. Failed rows have an
error code and a digest when the file could be read. Different paths in
`parsed_files` can have the same Atom ID.

Rust reads the Active Tier -1 Project Manifest at startup. It validates
the header and the literal settings in a `ComponentManifest` or wrapped
`ProjectManifest` declaration. The selected
control directory uses the Unicode case-folded Project name. It is
`<Project>/.anechoic_<name>` or `<Project>/_anechoic_<name>`. When the root
prefix is absent, exactly one of those directories must exist. Names must
match the actual directory entries. Rust skips reserved control roots
and rejects symlinked control candidates. For this Project, Rust selects
`_anechoic_anechoic`.
If the Manifest is missing or invalid, the loader exits with an error
before it creates a staging directory.

Rust stages only Markdown files in the selected directory tree with names
that match `<prefix>-T-*`, `<prefix>-S-*`, or `<prefix>-P-*`. The root
Project Manifest supplies settings. Paths below the control directory
must be UTF-8. Restart the loader after a change to
the Project name, Atom prefix, or control directory prefix.

Build with the pinned Rust toolchain and DuckDB 2.0.0. Set the limits while
compiling. Changing either value recompiles the binary. The defaults are
256 rows and 67,108,864 input bytes. Rust flushes before the next row would
exceed either limit. An input too large for one batch gets a diagnostic row.
If that row alone exceeds the byte estimate, Rust writes it in its own batch.
These bounds apply to staging input. A startup transaction spans all
batches in its phase. Measure process RSS to include DuckDB's working
memory.

Run from the repository root.

```sh
project="$PWD"
engine="$project/LAYER_4_ENGINE_STUDIO_C14"
crate="$engine/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/ADAPTERS_C30/atom_ingest"
manifest=AN-S-3037-SPEC-PROJECT_MANIFEST--declare-anechoic.md
(
  cd "$crate" &&
    ANECHOIC_INGEST_BATCH_ROWS=256 ANECHOIC_INGEST_BATCH_BYTES=67108864 \
      cargo run --locked --release -- "$project" "$manifest" /tmp/atom-stage
)
```

Add `--watch` to keep staging changes in the same output file using native
notifications. The recursive watch excludes symlinked directories. If
Notify cannot watch the selected tree, the loader
commits startup staging and exits with an error. Use `--resume` for a
one-shot update based on stored file versions. The output directory
must be outside the Project and must not already exist for a fresh
capture. The database is `atom-stage/capture.duckdb`.

Notify uses FSEvents on macOS and inotify on Linux. For WSL2 live
watching, keep the Project on the Linux filesystem. Windows-side edits
under `/mnt/c` can bypass inotify. The source reader uses Unix file APIs.
[Notify platform notes](https://docs.rs/notify/9.0.0/notify/#known-problems)

Changes through a hard link inside the control tree reconcile the staged
paths that share that file, even when the link is in an excluded folder.
Use `--resume` to capture changes made through a hard link outside the
watched tree.

At startup, the loader commits non-archived files before it reads files
under `09_archived`. The Archive phase has its own transaction. Add
`--skip-archives` to exclude Archive carriers from staging. With
`--watch`, Notify can still report events from those directories.
The loader groups queued paths in one transaction. If the queue loses
events or a directory changes, it checks the selected tree against the
stored file versions and commits the reconciled rows in one transaction.
If the control directory is replaced, the loader restores the recursive
watch before reconciliation, including when the original directory returns.
When the control directory disappears, the loader clears its staged rows
and waits for the directory to return under its declared spelling. A
symlink or file at that path causes an error. Each scan checks the
directory identity before it commits.
A full application queue triggers reconciliation on the existing watch.
The watcher checks the Project directory identity on each wait. If the
Project root changes, the loader exits and requires a restart. For an
ambiguous rename, the loader looks for staged children of the old path.
During each scan, the loader keeps one parent directory handle for
consecutive files. It checks the directory identity when leaving the
group and rechecks the contributing parents before committing. A failed
identity check rolls back the scan transaction.

Use `--resume` with an existing staging database made for the same Project,
Manifest, Archive mode, and byte limit. Rust checks the stored file version
against the device, inode, size, modification time, and change time. It
reuses matching rows, computes SHA-256 for newly read files, and removes
rows for absent files. The version check uses filesystem metadata.
The restart keeps the path and version index in memory. A fresh staging
run reads and hashes the full selected scope. When the parser revision
changes, seed a fresh staging directory. Then use `--resume` with that
directory.

The DuckDB Rust bindings can download the pinned shared library or use
`DUCKDB_LIB_DIR`. When running the compiled binary directly, make that
library available through the system loader. The binary uses its compiled
limits regardless of environment variables set at launch.

## Rust tooling

Each directory with Rust source has one `__shared.rs` entry. Callers in
other packages use that entry. Keep each directory to five child folders
and seven files. The child folder count excludes `__tests` folders. Each
Rust module is at most 6 KiB.

Run `./atom_ingest__shared.sh` from this crate. The script checks formatting, runs
Clippy with warnings treated as errors, and runs the tests. The tests
check the package layout and size limits, fuzz the framing and Manifest
parsers with repeatable byte mutations, and compare native watch results
to a fresh load after each file change. CI runs these checks on Linux and
macOS. Both Cargo checks use the lockfile and the release profile.

The manifest forbids unsafe code and denies discarded must-use results,
explicit panics, debug macros, unfinished code, and direct `unwrap` or
`expect` calls.

Open this crate directory in an editor with a
[rust-analyzer client](https://rust-analyzer.github.io/book/installation.html).
Rustup installs the analyzer and standard library sources with the pinned
toolchain. The analyzer uses this crate's Cargo manifest and build script.

The [RustSec audit](https://rustsec.org/) checks the locked Rust
dependencies against current advisories. The image test suite checks the
lockfile from the immutable candidate image. A weekly CI run checks the
source lockfile. Run that same audit locally from this crate.

```sh
sh audit/audit__shared.sh < Cargo.lock
```

## Pipeline checks

- **Watch recovery.** Watch directories before scanning and reconcile
  from disk after a Notify rescan flag or a full event queue. Verify
  replace-on-save, renames, deletes, and convergence after a burst on each
  supported backend. [Notify behavior](https://docs.rs/notify/9.0.0/notify/)
  and [rescan flags](https://docs.rs/notify-types/latest/notify_types/event/struct.Event.html#method.need_rescan).
- **Bounded input.** Cap reads even if a file grows after the metadata
  check. Keep both compile-time batch limits and bound any added worker
  queues. Exercise both limits with small test settings. Check that
  changing the byte limit preserves the expected file counts before
  comparing timings.
  [Rust read limit](https://doc.rust-lang.org/std/io/trait.Read.html#method.take)
  and [bounded channels](https://doc.rust-lang.org/std/sync/mpsc/fn.sync_channel.html).
- **Atomic writes.** Keep one writer for this staging file. Use DuckDB
  appenders, check each flush, and commit explicitly. Exercise rollback
  between startup phases and check that a malformed carrier appears only
  in `failed_files`. [DuckDB Rust import](https://duckdb.org/docs/current/clients/rust/data_import).
- **Parser parity.** Compare valid and malformed inputs with the current
  runtime before cutover. Include missing delimiters, duplicate keys,
  aliases, nesting and event limits, UTF-8, and line endings.
- **Performance.** Use a locked release build and a pinned Project
  snapshot. Measure startup through `SELECT count(*) FROM atoms` in
  Workbench with Archive skipped and with Archive loaded. Record elapsed
  time, CPU, disk reads, and peak, median, and mean RSS. Use release line
  tables for a separate CPU profile.
  [Cargo profiles](https://doc.rust-lang.org/cargo/reference/profiles.html)
  and [Rust profiling](https://nnethercote.github.io/perf-book/profiling.html).

This staging command is a standalone integration trial. Its YAML parser
preserves the header and body and extracts native identity, Status, and
Version. It resolves supported YAML scalar values before extraction and
checks identity aliases within each carrier. The staged text preserves
source line endings. Literal Unicode line and paragraph separators in a
YAML Header produce a `YAML_UNSUPPORTED` diagnostic. Production Model
admission and cross-Atom checks occur downstream.

The main libraries are `notify` 9.0.0 (CC0-1.0), `saphyr-parser` 0.4.0
(MIT or Apache-2.0), and `duckdb` 1.20000.2 (MIT).
[pulldown-cmark](https://docs.rs/pulldown-cmark/0.13.6/pulldown_cmark/)
and [RustPython's parser](https://docs.rs/rustpython-parser/0.4.0/rustpython_parser/)
read the Manifest block as Markdown and Python syntax. Cargo pins the
dependencies in the lockfile.

## Event source

Build with `--no-default-features --features event-source` to enable
`--event-source PROJECT CONTROL [--startup-fence] [SNAPSHOT]`, where
PROJECT is the admitted absolute, canonical Project root and CONTROL is its
selected root-relative directory name. SNAPSHOT is an optional canonical
absolute file path inside the Project. This mode does not open a database or select a write grant. One process
owns one Project registration; hosts can run one per mounted Project. The
internal `--startup-fence` option lets a polling host take one baseline, wait
for one byte on stdin, then rescan and request full reconciliation. Native
registration continues while the host starts.

Studio uses `ANECHOIC_ATOM_INGEST` for Rust capture and the watcher by default.
For the host-only Python capture comparison, set `ANECHOIC_ATOM_INGEST=python`.
The Rust watcher then uses `ANECHOIC_ATOM_WATCHER` or finds
`anechoic-atom-ingest` on PATH. Dev E2E builds and configures the watcher if
the comparison did not supply one. A missing watcher stops Project startup.

The process emits newline-delimited JSON. Each batch has `project`, `changes`,
`reconcile`, `coverage_lost`, `coverage`, and `watch_backend` (`native` or
`poll`). Each change has a `kind` and ordered Project-relative `paths`; rename
pairs retain their order. The source reports admitted Project sources and the
selected control directory. Excluded framework and protected paths are omitted.

The first batch requests full recovery. `coverage_lost` identifies unreliable
coverage that requires full recovery; `reconcile` can also be set for a covered
change. `coverage` is false when the control directory cannot be watched or
scanned. The source does not dispatch loader work.

On macOS and in the Docker runtime namespace, the event source polls source
metadata once per second for bind-mount compatibility. It pairs moves when
the file identity is unique in both scans. Ambiguous changes, coverage loss,
and batches over 64 changes request reconciliation. Changes that begin and end
between scans can be coalesced; the host reconciles the current Project state.
