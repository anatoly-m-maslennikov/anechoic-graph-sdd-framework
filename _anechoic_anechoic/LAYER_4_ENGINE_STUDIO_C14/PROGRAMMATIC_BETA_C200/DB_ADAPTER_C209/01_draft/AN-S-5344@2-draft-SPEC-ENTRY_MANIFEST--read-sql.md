---
atom_family: SPEC
atom_id: AN-S-5344
container:
  component: C209
tier: 2
context:
  template: entry_manifest
  viewpoint: SPEC
state:
  status: draft
  version: 2
  updated_at: '2026-12-05T10:44:36.186734+00:00'
---
## Summary

read_sql

## Identity

```lean
import DbAdapterContract
import RuntimeEntries
import StorageContract

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint

def entryIdentity : EntryIdentity := ⟨.dbAdapter, "read_sql", .endpoint⟩
```

## Purpose

Run one scoped read through the DB Adapter.

## Contract declaration

Use `database_unavailable` for an inaccessible database, `table_read_failed`
for a failed read with a known table, and `unexpected_table_structure`
when the observed structure differs from the declared expectation.

```lean
def entryContract (binding : Anechoic.LocalDatabase.LocalBinding) :=
  Anechoic.DbAdapter.read_sql binding
```

## Solution declaration

```lean
@[solution_function]
def read_sql : Option (List Step) :=
  (storageEntries.find? (fun candidate => candidate.identity == entryIdentity)).map (·.solution)
```
