---
atom_family: SPEC
atom_id: AN-S-5346
container:
  component: C209
tier: 2
context:
  template: endpoint_manifest
  viewpoint: SPEC
state:
  status: draft
  version: 2
  updated_at: '2026-12-05T10:44:36.186734+00:00'
---

## Summary

provision_database

## Purpose

Forward authorized database creation to the DB Server.

## Identity

```lean
import C209

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint
open Anechoic.LocalDatabase Anechoic.DbAdapter.Solution

def entryIdentity : EntryIdentity := ⟨.dbAdapter, "provision_database", .endpoint⟩
```

## Contract

```lean
def entryContract (binding : Anechoic.LocalDatabase.LocalBinding) :=
  Anechoic.DbAdapter.provision_database binding
```

## Solution

```lean
@[solution_function]
def provision_database (exchange : Exchange) (server : ServerCalls) (database : DatabasePath) :
    DatabaseReply CreatedDatabase :=
  provision_on_server exchange server database
```
