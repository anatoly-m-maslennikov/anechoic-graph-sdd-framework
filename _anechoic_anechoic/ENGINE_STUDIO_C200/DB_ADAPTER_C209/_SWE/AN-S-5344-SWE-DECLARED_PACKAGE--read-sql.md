---
atom_family: SPEC
atom_id: AN-S-5344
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

read_sql

## Purpose

Run one scoped read through the DB Adapter. Return rows that fit the
reported columns so the caller can check the declared table structure.

### Acceptance

- Dispatch only through an RO handle whose admitted identity C202 verifies
  before reuse or query.
- C202 executes the read in its native read-only transaction and settles it
  before the reply is forwarded.

## Formal Identity

```lean
import C209

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint
open Anechoic.LocalDatabase Anechoic.DbAdapter.Solution

def endpoint_identity : EndpointIdentity := ⟨.dbAdapter, "read_sql", some .service⟩
def endpoint_id : String := "EP8"
```

## Formal Access

```lean
def access : FormalSpec.Api.Access := Anechoic.DbAdapter.access
```

## Formal Contract

```lean
def read_sql (binding : Anechoic.LocalDatabase.LocalBinding) : FormalSpec.Api.ImportContract access :=
  Anechoic.DbAdapter.read_sql binding
```

## Formal Solution

```lean
@[endpoint]
def read_sql (exchange : Exchange) (server : ServerCalls) (request : ReadRequest) : DatabaseReply QueryRows :=
  read_on_server exchange server request
```
