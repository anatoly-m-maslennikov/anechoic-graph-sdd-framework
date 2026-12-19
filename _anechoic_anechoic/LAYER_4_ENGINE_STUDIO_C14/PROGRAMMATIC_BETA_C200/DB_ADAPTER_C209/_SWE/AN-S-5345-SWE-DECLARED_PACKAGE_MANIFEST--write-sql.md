---
atom_family: SPEC
atom_id: AN-S-5345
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

write_sql

## Purpose

Run an owned ordered write batch through the DB Adapter.

## Formal Identity

```lean
import C209

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint
open Anechoic.LocalDatabase Anechoic.DbAdapter.Solution

def entryIdentity : EntryIdentity := ⟨.dbAdapter, "write_sql", .endpoint⟩
```

## Formal Contract

```lean
def entryContract (binding : Anechoic.LocalDatabase.LocalBinding) :=
  Anechoic.DbAdapter.write_sql binding
```

## Formal Solution

```lean
@[endpoint]
def write_sql (exchange : Exchange) (server : ServerCalls) (request : TransactionRequest) :
    DatabaseReply CommitReceipt :=
  write_on_server exchange server request
```
