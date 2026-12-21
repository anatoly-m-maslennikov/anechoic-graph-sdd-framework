// DuckDB 2.0.0-only C202 existing-file native opener.
#pragma once

#include "duckdb.h"

#ifdef __cplusplus
#include "duckdb.hpp"

#include <cstdint>
#include <memory>
#include <string>

namespace c202_existing_open {

struct FileIdentity {
	uint64_t device;
	uint64_t inode;
};

// Both connections are deliberately made from one DuckDB object. The caller
// applies C202's RO statement policy to ro; it must not open a second DuckDB
// database with READ_ONLY, because that would no longer be the shared instance.
struct Opened {
	std::unique_ptr<duckdb::DuckDB> database;
	std::unique_ptr<duckdb::Connection> ro;
	std::unique_ptr<duckdb::Connection> rw;
};

// Opens exactly `canonical_primary` or fails. `canonical_primary` must be an
// absolute canonical POSIX path, and expected must come from an admission-time
// lstat/fstat of the selected regular file. No create-capable fallback exists.
//
// This prototype is intentionally POSIX-only. Its VFS holds the parent
// directory FD and uses openat/renameat/unlinkat for the primary and DuckDB's
// three recovery sidecars: .wal, .wal.checkpoint, and .wal.recovery.
Opened OpenExistingShared(const std::string &canonical_primary, FileIdentity expected);

} // namespace c202_existing_open

extern "C" {
#endif

// On success, *out owns the already-open database through DuckDB 2.0.0's
// official C API DatabaseWrapper and must be released with duckdb_close.
// On failure, *out is null; *out_error (if provided) is duckdb_malloc-owned
// and must be released with duckdb_free. Neither output may alias the other.
// The path must be canonical and admission must supply its device/inode.
duckdb_state anechoic_c202_open_existing(const char *path, uint64_t device, uint64_t inode, duckdb_database *out,
                                         char **out_error)
#ifdef __cplusplus
    noexcept
#endif
    ;

#ifdef __cplusplus
}
#endif
