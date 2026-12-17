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
extension and enables its grammar. The DuckDB C API Manifest
declares the Rust library binding used by the DB Server.

[DuckDB graph queries](https://duckdb.org/docs/current/guides/sql_features/graph_queries)
[DuckPGQ extension](https://duckdb.org/community_extensions/extensions/duckpgq)

## Identity

```lean
import ImportManifest

open FormalSpec

namespace MainImports.duckpgq

def identity : ImportIdentity where
  registry := .duckdbCommunity
  package := "duckpgq"
  moduleName := "duckpgq"

end MainImports.duckpgq
```

## Contract

```lean
namespace MainImports.duckpgq

def manifest : ImportManifest := ⟨identity, ["CREATE PROPERTY GRAPH", "GRAPH_TABLE"]⟩

end MainImports.duckpgq
```

## Solution

```lean
namespace MainImports.duckpgq

def solution : ImportBinding manifest := ⟨identity.moduleName, manifest.exports, rfl, rfl⟩

end MainImports.duckpgq
```
