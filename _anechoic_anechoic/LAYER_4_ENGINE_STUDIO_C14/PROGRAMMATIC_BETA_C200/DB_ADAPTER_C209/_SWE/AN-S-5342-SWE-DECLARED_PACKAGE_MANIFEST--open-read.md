---
atom_family: SPEC
atom_id: AN-S-5342
container:
  component: C209
tier: 2
context:
  template: declared_package_manifest
  viewpoint: SWE
state:
  status: active
  version: 2
  updated_at: '2026-12-19T11:44:07Z'
---

## Summary

open_read

## Purpose

Give an admitted DB client a read-only handle.

## Formal Identity

```lean
import C209

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint
open Anechoic.LocalDatabase Anechoic.DbAdapter.Solution

def entryIdentity : EntryIdentity := ⟨.dbAdapter, "open_read", .endpoint⟩
```

## Formal Contract

```lean
def entryContract (binding : Anechoic.LocalDatabase.LocalBinding) :=
  Anechoic.DbAdapter.open_read binding
```

## Formal Solution

```lean
@[endpoint]
def open_read (exchange : Exchange) (server : ServerCalls) (database : DatabasePath) :
    DatabaseReply (Connection .ro) :=
  open_on_server exchange server .ro database
```
