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

Run an owned RW statement for a trusted local DuckDB administrator. Native
DuckDB may read, write, or administer data, including across local databases.
Retain ordered atomic batches only for authorized internal operations.

### Acceptance

- Submit one bound statement for an ordinary RW call. Reject empty requests
  and reject ordinary requests with more than one statement before dispatch.
  Admit a multi-statement batch only for the original caller's authorized
  internal operation, and preserve that authority at the C202 hop.
- Forward the matching commit receipt and ordered statement results unchanged
  after validating correlation, count, and row shape. Do not strip query rows.
- Accept confirmed abort or busy evidence only for the exact invocation,
  connection, and transaction. After possible dispatch, missing or foreign
  evidence leaves the outcome unknown. Do not retry or forward partial results.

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
    DatabaseReply TransactionResult :=
  write_on_server exchange server request
```
