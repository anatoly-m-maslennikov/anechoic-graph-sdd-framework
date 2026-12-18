---
atom_family: SPEC
atom_id: AN-S-5344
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

read_sql

## Purpose

Run one scoped read through the DB Adapter. Return rows that fit the
reported columns so the caller can check the declared table structure.

## Identity

```lean
import C209

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint
open Anechoic.LocalDatabase Anechoic.DbAdapter.Solution

def entryIdentity : EntryIdentity := ⟨.dbAdapter, "read_sql", .endpoint⟩
```

## Contract

```lean
def entryContract (binding : Anechoic.LocalDatabase.LocalBinding) :=
  Anechoic.DbAdapter.read_sql binding
```

## Solution

```lean
@[solution_function]
def read_sql (exchange : Exchange) (server : ServerCalls) (request : ReadRequest) : DatabaseReply QueryRows :=
  read_on_server exchange server request
```
