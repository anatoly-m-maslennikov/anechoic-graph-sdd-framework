---
atom_family: SPEC
atom_id: AN-S-5340
container:
  component: C202
tier: 2
context:
  template: declared_package
  viewpoint: SWE
state:
  status: active
  version: 3
  updated_at: '2026-12-20T20:52:50Z'
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-5340@2
---

## Summary

open_database

## Purpose

Open the requested existing database in the selected access mode, pinned to
its expected admitted file identity.

### Acceptance

- Admit with a native no-create open that verifies the expected identity; a
  path check before or after a create-capable open is insufficient.
- A missing or replaced target fails without creating a replacement or issuing
  or reusing a handle. Recheck that identity before reuse or query.
- The same admitted identity backs both logical RO and RW connections.

## Formal Identity

```lean
import C202

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint
open Anechoic.LocalDatabase Anechoic.DbServer.Solution

def endpoint_identity : EndpointIdentity := ⟨.dbServer, "open_database", some .service⟩
def endpoint_id : String := "EP2"
```

## Formal Access

```lean
def access : FormalSpec.Api.Access := Anechoic.DbServer.access
```

## Formal Contract

```lean
def open_database (binding : Anechoic.LocalDatabase.LocalBinding) (mode : FormalSpec.AccessMode) : FormalSpec.Api.IpcContract access :=
  Anechoic.DbServer.open_database binding mode
```

## Formal Solution

```lean
namespace Anechoic.DbServer.open_database

@[imports] def imports : FormalSpec.SolutionImports :=
  [.module "libduckdb_sys"]

end Anechoic.DbServer.open_database

@[endpoint]
def open_database (exchange : Exchange) (native : NativeOperations) (registry : ConnectionRegistry)
    (mode : FormalSpec.AccessMode) (database : DatabasePath) :
    ConnectionRegistry × DatabaseReply (Connection mode) :=
  match open_in_requested_mode exchange native registry mode database with
  | .ok (updated, connection) => (updated, reply (.ok connection))
  | .error error => (registry, reply (.error error))
```
