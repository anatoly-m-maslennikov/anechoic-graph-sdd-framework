---
atom_family: SPEC
atom_id: AN-S-5343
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

open_write

## Purpose

Give an admitted DB client a read/write handle for the expected existing
file identity.

### Acceptance

- Forward only C202's native no-create, identity-pinned RW admission.
- On a missing or replaced target, return failure without creating a file or
  issuing or reusing a handle; RO and RW address C202's same admitted identity.

## Formal Identity

```lean
import C209

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint
open Anechoic.LocalDatabase Anechoic.DbAdapter.Solution

def endpoint_identity : EndpointIdentity := ⟨.dbAdapter, "open_write", some .service⟩
def endpoint_id : String := "EP7"
```

## Formal Access

```lean
def access : FormalSpec.Api.Access := Anechoic.DbAdapter.access
```

## Formal Contract

```lean
def open_write (binding : Anechoic.LocalDatabase.LocalBinding) : FormalSpec.Api.ImportContract access :=
  Anechoic.DbAdapter.open_write binding
```

## Formal Solution

```lean
@[endpoint]
def open_write (exchange : Exchange) (server : ServerCalls) (database : DatabasePath) :
    DatabaseReply (Connection .rw) :=
  open_on_server exchange server .rw database
```
