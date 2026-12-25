---
atom_family: SPEC
atom_id: AN-S-5342
container:
  component: C209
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

open_read

## Purpose

Give an admitted DB client a read-only handle for the expected existing
file identity.

### Acceptance

- Forward only C202's native no-create, identity-pinned RO admission.
- On a missing or replaced target, return failure without creating a file or
  issuing or reusing a handle.

## Formal Identity

```lean
import C209

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint
open Anechoic.LocalDatabase Anechoic.DbAdapter.Solution

def endpoint_identity : EndpointIdentity := ⟨.dbAdapter, "open_read", some .service⟩
def endpoint_id : String := "EP6"
```

## Formal Access

```lean
def access : FormalSpec.Api.Access := Anechoic.DbAdapter.access
```

## Formal Contract

```lean
def open_read (binding : Anechoic.LocalDatabase.LocalBinding) : FormalSpec.Api.ImportContract access :=
  Anechoic.DbAdapter.open_read binding
```

## Formal Solution

```lean
@[endpoint]
def open_read (exchange : Exchange) (server : ServerCalls) (database : DatabasePath) :
    DatabaseReply (Connection .ro) :=
  open_on_server exchange server .ro database
```
