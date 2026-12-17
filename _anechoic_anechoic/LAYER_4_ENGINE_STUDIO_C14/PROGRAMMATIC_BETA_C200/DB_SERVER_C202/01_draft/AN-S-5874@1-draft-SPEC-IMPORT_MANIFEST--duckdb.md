---
atom_family: SPEC
atom_id: AN-S-5874
container:
  component: C202
tier: 2
context:
  template: import_manifest
  viewpoint: SPEC
state:
  status: draft
  version: 1
---

## Summary

DuckDB C API Import Manifest

## Purpose

Provide the DB Server's principal DuckDB connection and query operations. The predecessor Rust kernel supplies the source evidence for this binding.

[Upstream API](https://duckdb.org/docs/stable/clients/c/overview)

For SQL property graph queries, see the separate DuckPGQ Import Manifest.

## Identity

```lean
import ImportManifest

open FormalSpec

namespace MainImports.duckdb

def identity : ImportIdentity where
  registry := .cratesIo
  package := "libduckdb-sys"
  moduleName := "libduckdb_sys"

end MainImports.duckdb
```

## Contract

```lean
namespace MainImports.duckdb

def manifest : ImportManifest := ⟨identity, ["duckdb_open_ext", "duckdb_connect", "duckdb_extract_statements",
    "duckdb_prepare_extracted_statement", "duckdb_execute_prepared",
    "duckdb_execute_prepared_streaming", "duckdb_fetch_chunk", "duckdb_disconnect",
    "duckdb_close"]⟩

end MainImports.duckdb
```

## Solution

```lean
namespace MainImports.duckdb

def solution : ImportBinding manifest := ⟨identity.moduleName, manifest.exports, rfl, rfl⟩

end MainImports.duckdb
```
