---
atom_family: SPEC
atom_id: AN-S-5341
container:
  component: C202
tier: 2
context:
  template: declared_package
  viewpoint: SWE
state:
  status: active
  version: 2
  updated_at: '2026-12-19T11:44:07Z'
---

## Summary

execute_query

## Purpose

Execute the submitted SQL on the live connection and report its outcome.

## Formal Identity

```lean
import C202

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint
open Anechoic.LocalDatabase Anechoic.DbServer.Solution

def endpoint_identity : EndpointIdentity := ⟨.dbServer, "execute_query", some .service⟩
def endpoint_id : String := "EP3"
```

## Formal Access

```lean
def access : FormalSpec.Api.Access := Anechoic.DbServer.access
```

## Formal Contract

```lean
def execute_query (binding : Anechoic.LocalDatabase.LocalBinding) (mode : FormalSpec.AccessMode) : FormalSpec.Api.IpcContract access :=
  Anechoic.DbServer.execute_query binding mode
```

## Formal Solution

```lean
namespace Anechoic.DbServer.execute_query

@[imports] def imports : FormalSpec.SolutionImports :=
  [.module "libduckdb_sys"]

end Anechoic.DbServer.execute_query

@[endpoint]
def execute_query (exchange : Exchange) (native : NativeOperations) (registry : ConnectionRegistry)
    (active : List NativeWrite) (mode : FormalSpec.AccessMode) :
    (sql_signature mode).1 → Option (List NativeWrite × DatabaseReply (sql_signature mode).2) :=
  match mode with
  | .ro => fun request => some (active, reply (read_from_open_connection exchange native registry request))
  | .rw => execute_owned_write exchange native registry active
```
