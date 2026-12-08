---
atom_family: SPEC
atom_id: AN-S-5414
container:
  component: C221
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

saved_sql

## Identity

```lean
import CompleteInventory

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint

def entryIdentity : EntryIdentity := ⟨.workbench, "saved_sql", .apiGroup⟩
```

## Purpose

Keep and retrieve named SQL definitions.

## Contract declaration

```lean
def entryContract := (apiGroup "saved_sql" "Keep and retrieve named SQL definitions." consoleSavedEntries).members
```

## Solution declaration

```lean
def entrySolution := (apiGroup "saved_sql" "Keep and retrieve named SQL definitions." consoleSavedEntries).solution
```

## Exact member refs

- [AN-S-5406@2-draft](AN-S-5406@2-draft-SPEC-ENTRY_MANIFEST--view-save-sql.md) · view_save_sql
- [AN-S-5407@2-draft](AN-S-5407@2-draft-SPEC-ENTRY_MANIFEST--query-load.md) · query_load
- [AN-S-5408@2-draft](AN-S-5408@2-draft-SPEC-ENTRY_MANIFEST--query-saved-list.md) · query_saved_list
- [AN-S-5409@2-draft](AN-S-5409@2-draft-SPEC-ENTRY_MANIFEST--view-save-existing.md) · view_save_existing
