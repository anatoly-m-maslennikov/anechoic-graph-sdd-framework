---
atom_family: SPEC
atom_id: AN-S-5339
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

create_database

## Purpose

Create an empty database at the admitted path without overwriting an
existing target. If cleanup fails after confirmed creation, retain the database
and report its creation receipt.

### Acceptance

- Native creation is exclusive: an existing target is refused, never replaced.
- A successful reply correlates the invocation, requested path, and server
  instance; cleanup failure retains that same creation receipt.

## Formal Identity

```lean
import C202

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint
open Anechoic.LocalDatabase Anechoic.DbServer.Solution

def endpoint_identity : EndpointIdentity := ⟨.dbServer, "create_database", some .runtime_start_stop⟩
def endpoint_id : String := "EP1"
```

## Formal Access

```lean
def access : FormalSpec.Api.Access := Anechoic.DbServer.access
```

## Formal Contract

```lean
def create_database (binding : Anechoic.LocalDatabase.LocalBinding) : FormalSpec.Api.IpcContract access :=
  Anechoic.DbServer.create_database binding
```

## Formal Solution

```lean
namespace Anechoic.DbServer.create_database

@[imports] def imports : FormalSpec.SolutionImports :=
  [.module "libduckdb_sys"]

end Anechoic.DbServer.create_database

@[endpoint]
def create_database (exchange : Exchange) (native : NativeOperations) (database : DatabasePath) :
    DatabaseReply CreatedDatabase :=
  reply (create_at_unoccupied_path exchange native database)
```
