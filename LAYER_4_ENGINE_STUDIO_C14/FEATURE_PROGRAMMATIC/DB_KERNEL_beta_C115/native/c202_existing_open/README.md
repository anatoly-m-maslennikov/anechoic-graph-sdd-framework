# C202 admitted-existing DuckDB opener

C202's socket routes use this bridge when built with the opt-in
`c202-native-open` feature. The Rust registry uses the pinned C API wrapper
returned by `anechoic_c202_open_existing`. The default C115 build does not link
this bridge.

## Exact version boundary

This code was written against the source in:

```
/tmp/c202-build.ZEWelb/cargo/registry/src/*/libduckdb-sys-1.20000.2/duckdb.tar.gz
```

The adjacent crate's `.duckdb-release` identifies that archive as DuckDB `v2.0.0`, commit `d54cbbe3df17e8e5ce68312f483b4155836112aa`. It deliberately uses DuckDB C++ internals (`DBConfig`, `VirtualFileSystem`, and `FileSystem`), rather than the create-capable C API. Do not use it with another DuckDB source or binary.

## Design and guarantees

`OpenExistingShared(path, {device, inode})`:

- requires an absolute canonical primary path and rechecks `realpath`;
- opens and retains the primary parent directory as an FD;
- checks the primary with `openat(parent_fd, name, O_NOFOLLOW)` and `fstat`; its device/inode must equal the admitted identity;
- registers the admitted primary and its sidecars as a `VirtualFileSystem` subsystem; other paths use the standard local filesystem;
- makes DuckDB's preliminary `FileExists(primary)` return true only for that identity. Therefore the 2.0.0 `StorageManager` `!FileExists` create branch cannot be selected;
- rejects create, truncate/overwrite, exclusive-create, append, non-regular-file, symlink, and identity mismatch for the pinned primary;
- permits only the DuckDB 2.0.0 sidecar names `primary.wal`, `primary.wal.checkpoint`, and `primary.wal.recovery`. Their open/create/remove/rename actions use `openat`/`unlinkat`/`renameat` on the retained parent FD, and opened descriptors are checked against an `fstatat(..., AT_SYMLINK_NOFOLLOW)` of that directory entry;
- rejects `MemoryMapFile` and `DIRECT_IO`, so no unanchored mmap/direct-I/O alternative is available;
- requires and explicitly registers the compiled-in JSON extension used by Stage 1; autoload, autoinstall, and loading external extension files stay disabled;
- creates exactly one `duckdb::DuckDB` object and creates both logical RO and RW `Connection`s from it. RO is deliberately not a separate native `READ_ONLY` database. The C202 statement/batch policy must enforce its RO semantics before using `Opened::ro`.

The anchored rules apply to the primary and its recognized WAL files, not to
other local paths. The trusted RW administrator may attach other databases or
otherwise access local resources available to the process. This is not a SQL
sandbox.

## Build review procedure (do this only in a fresh `/tmp` tree)

These commands do not vendor DuckDB into this repository and do not modify the crate registry. They compile the C++ object against the exact archive headers. See the [crate README](../../README.md) for the Cargo feature build.

```sh
set -eu
PROTO=/Users/am/Documents/My_Repos/anechoic-graph-sdd-framework/LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/DB_KERNEL_beta_C115/native/c202_existing_open
REGISTRY=/tmp/c202-build.ZEWelb/cargo/registry/src/index.crates.io-1949cf8c6b5b557f/libduckdb-sys-1.20000.2
WORK=$(mktemp -d /tmp/c202-existing-open.XXXXXX)
trap 'rm -rf "$WORK"' EXIT

tar -xzf "$REGISTRY/duckdb.tar.gz" -C "$WORK"
grep -Fx 'DUCKDB_RELEASE_VERSION=v2.0.0' "$REGISTRY/.duckdb-release"
grep -Fx 'DUCKDB_RELEASE_COMMIT=d54cbbe3df17e8e5ce68312f483b4155836112aa' "$REGISTRY/.duckdb-release"

c++ -std=c++17 -DNDEBUG -fPIC \
  -I"$PROTO" \
  -I"$WORK/duckdb" \
  -I"$WORK/duckdb/src/include" \
  -c "$PROTO/c202_existing_open.cpp" \
  -o "$WORK/c202_existing_open.o"
```

Link the bridge and Rust bindings against DuckDB from the exact `libduckdb-sys 1.20000.2` archive, not a system installation. The C ABI checks the linked version and source ID before publishing the handle. The Rust registry passes `(st_dev, st_ino)` and owns the returned C API database and both connections. Do not substitute a create-capable open, a path re-check, a separately opened read-only database, or another DuckDB version.

## Required independent functional checks

Before any production integration, the native owner should run these only on disposable, valid databases:

1. Create a valid disposable database normally, capture its `st_dev/st_ino`, then use `OpenExistingShared`; use `rw` to write and `ro` to read the same committed value.
2. Provide a nonexistent primary path and confirm the call fails and no primary or sidecar is created.
3. Provide the right path with a deliberately wrong device/inode and confirm it fails before a DuckDB handle is published.
4. Force normal WAL/checkpoint activity and recovery from a disposable valid database; confirm the only sidecar names reached are the three anchored names above.
5. Attempt `IO_MODE=MMAP` and a direct-I/O request and confirm each fails rather than falling back.

Disposable C++ and linked Rust probes passed shared RO/RW visibility, reopen, and missing-file refusal. The Rust probe also covered handle reuse, exclusive creation, `RETURNING`, and rollback without partial writes. The C209/C202 process test also verifies grant/mode refusals, local cross-database SQL, and recovery of a committed WAL after abrupt process termination. It is not an exhaustive crash-recovery test.
