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

Open the admitted database with the selected access mode.

## Identity

```lean
import C202

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint
open Anechoic.LocalDatabase Anechoic.DbServer.Solution

def entryIdentity : EntryIdentity := ⟨.dbServer, "open_database", .endpoint⟩
```

## Contract

```lean
/-
Return the existing connection for the requested path and access mode
when this server instance already opened it. Otherwise open once and
retain the connection until the server stops.
-/

def entryContract (binding : Anechoic.LocalDatabase.LocalBinding) (mode : FormalSpec.AccessMode) :=
  Anechoic.DbServer.open_database binding mode
```

## Solution

```lean
/-
`open_database` opens an existing database in the requested RO or RW mode. Reuse one connection for each path and mode until the server stops. Callers using that connection share its SQL session state. A new server instance starts with no issued connections.

Use the native open result for the requested mode before producing a receipt. Serialize lookup, native open and registration for each path and mode.

Load the packaged DuckPGQ extension and enable its SQL grammar on each
new Project SQL connection before registering its handle. If either step
fails, return `open_failed` and leave the connection unregistered.
A reused connection retains its initialized grammar. Project graph SQL
uses the existing `execute_query` Endpoint and its RO or RW rules.
-/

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
