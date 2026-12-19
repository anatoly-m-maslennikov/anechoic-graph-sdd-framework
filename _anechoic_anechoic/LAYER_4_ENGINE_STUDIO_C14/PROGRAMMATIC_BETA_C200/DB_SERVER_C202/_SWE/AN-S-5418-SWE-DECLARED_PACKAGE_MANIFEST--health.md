---
atom_family: SPEC
atom_id: AN-S-5418
container:
  component: C202
tier: 2
context:
  template: declared_package_manifest
  viewpoint: SWE
state:
  status: active
  version: 1
  updated_at: '2026-12-19T11:44:07Z'
---

## Summary

health

## Purpose

Report readiness of the local Rust DB Server on its Unix socket before
any Project database has to be open.

## Formal Identity

```lean
import C202

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint
open Anechoic.LocalDatabase Anechoic.DbServer.Solution

def entryIdentity : EntryIdentity := ⟨.dbServer, "health", .endpoint⟩
```

## Formal Contract

```lean
def entryContract (binding : Anechoic.LocalDatabase.LocalBinding) :=
  Anechoic.DbServer.health binding
```

## Formal Solution

```lean
@[endpoint]
def health (exchange : Exchange) (native : NativeOperations) (_ : Unit) : DatabaseReply StartupHealth :=
  reply (.ok (observe_readiness exchange native))
```
