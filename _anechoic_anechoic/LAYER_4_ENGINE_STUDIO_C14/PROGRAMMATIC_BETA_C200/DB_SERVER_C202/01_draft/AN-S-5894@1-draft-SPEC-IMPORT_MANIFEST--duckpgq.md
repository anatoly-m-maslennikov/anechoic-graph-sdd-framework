---
atom_family: SPEC
atom_id: AN-S-5894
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

DuckPGQ Import Manifest

## Purpose

Provide SQL property graph declarations and pattern queries over DuckDB
tables. DuckPGQ supplies `CREATE PROPERTY GRAPH` and `GRAPH_TABLE`.
The DB Server owns extension loading. Enable the DuckPGQ grammar on the
connections that execute SQL/PGQ.

The image provides an extension build compatible with its exact DuckDB
version and target platform. The predecessor DB kernel already loads the
extension and enables its grammar. The [DuckDB C API Manifest](./AN-S-5874@1-draft-SPEC-IMPORT_MANIFEST--duckdb.md)
declares the Rust library binding used by the DB Server.

[DuckDB graph queries](https://duckdb.org/docs/current/guides/sql_features/graph_queries)
[DuckPGQ extension](https://duckdb.org/community_extensions/extensions/duckpgq)

## Import declaration

```lean
import ImportManifest

open FormalSpec

namespace MainImports.duckpgq

def manifest : ImportManifest where
  registry := .duckdbCommunity
  package := "duckpgq"
  moduleName := "duckpgq"
  exports := ["CREATE PROPERTY GRAPH", "GRAPH_TABLE"]

end MainImports.duckpgq
```
