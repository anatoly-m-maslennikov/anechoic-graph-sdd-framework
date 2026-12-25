---
atom_family: SPEC
atom_id: AN-S-5346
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

provision_database

## Purpose

Forward authorized exclusive database creation to the DB Server.

### Acceptance

- Preserve C202's no-overwrite refusal and the creation reply's invocation,
  path, and server-instance correlation.
- After confirmed creation, forward a cleanup failure with its matching receipt
  rather than treating the retained database as absent.

## Formal Identity

```lean
import C209

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint
open Anechoic.LocalDatabase Anechoic.DbAdapter.Solution

def endpoint_identity : EndpointIdentity := ⟨.dbAdapter, "provision_database", some .runtime_start_stop⟩
def endpoint_id : String := "EP5"
```

## Formal Access

```lean
def access : FormalSpec.Api.Access := Anechoic.DbAdapter.access
```

## Formal Contract

```lean
def provision_database (binding : Anechoic.LocalDatabase.LocalBinding) : FormalSpec.Api.ImportContract access :=
  Anechoic.DbAdapter.provision_database binding
```

## Formal Solution

```lean
@[endpoint]
def provision_database (exchange : Exchange) (server : ServerCalls) (database : DatabasePath) :
    DatabaseReply CreatedDatabase :=
  provision_on_server exchange server database
```
