---
atom_family: SPEC
atom_id: AN-S-5340
container:
  component: C202
tier: 2
context:
  template: endpoint_manifest
  viewpoint: SPEC
state:
  status: draft
  version: 2
  updated_at: '2026-12-05T10:44:36.186734+00:00'
---

## Summary

open_database

## Purpose

Serialize lookup, open, and registration for each path and mode. Reuse
one connection for each pair. Bind the packaged DuckPGQ extension to the
installed DuckDB version and target platform.

## Identity

```lean
import C202

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint
open Anechoic.LocalDatabase Anechoic.DbServer.Solution

def entryIdentity : EntryIdentity := ⟨.dbServer, "open_database", .endpoint⟩
```

## Contract

```lean
def entryContract (binding : Anechoic.LocalDatabase.LocalBinding) (mode : FormalSpec.AccessMode) :=
  Anechoic.DbServer.open_database binding mode
```

## Solution

```lean
namespace Anechoic.DbServer.open_database

@[imports] def imports : FormalSpec.SolutionImports :=
  [.module "libduckdb_sys", .module "duckpgq"]

end Anechoic.DbServer.open_database

@[solution_function]
def open_database (exchange : Exchange) (native : NativeOperations) (registry : ConnectionRegistry)
    (mode : FormalSpec.AccessMode) (database : DatabasePath) :
    ConnectionRegistry × DatabaseReply (Connection mode) :=
  match open_in_requested_mode exchange native registry mode database with
  | .ok (updated, connection) => (updated, reply (.ok connection))
  | .error error => (registry, reply (.error error))
```
