---
atom_family: SPEC
atom_id: AN-S-5345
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

write_sql

## Purpose

Run an owned ordered write batch through the DB Adapter.

## Formal Identity

```lean
import C209

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint
open Anechoic.LocalDatabase Anechoic.DbAdapter.Solution

def endpoint_identity : EndpointIdentity := ⟨.dbAdapter, "write_sql", some .service⟩
def endpoint_id : String := "EP9"
```

## Formal Access

```lean
def access : FormalSpec.Api.Access := Anechoic.DbAdapter.access
```

## Formal Contract

```lean
def write_sql (binding : Anechoic.LocalDatabase.LocalBinding) : FormalSpec.Api.ImportContract access :=
  Anechoic.DbAdapter.write_sql binding
```

## Formal Solution

```lean
@[endpoint]
def write_sql (exchange : Exchange) (server : ServerCalls) (request : TransactionRequest) :
    DatabaseReply CommitReceipt :=
  write_on_server exchange server request
```
