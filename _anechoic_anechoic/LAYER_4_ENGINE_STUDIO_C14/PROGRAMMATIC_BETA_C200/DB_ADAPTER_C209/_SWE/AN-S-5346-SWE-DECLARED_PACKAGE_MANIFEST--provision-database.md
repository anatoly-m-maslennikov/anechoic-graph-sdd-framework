---
atom_family: SPEC
atom_id: AN-S-5346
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

provision_database

## Purpose

Forward authorized database creation to the DB Server.

## Formal Identity

```lean
import C209

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint
open Anechoic.LocalDatabase Anechoic.DbAdapter.Solution

def entryIdentity : EntryIdentity := ⟨.dbAdapter, "provision_database", .endpoint⟩
```

## Formal Contract

```lean
def entryContract (binding : Anechoic.LocalDatabase.LocalBinding) :=
  Anechoic.DbAdapter.provision_database binding
```

## Formal Solution

```lean
@[endpoint]
def provision_database (exchange : Exchange) (server : ServerCalls) (database : DatabasePath) :
    DatabaseReply CreatedDatabase :=
  provision_on_server exchange server database
```
