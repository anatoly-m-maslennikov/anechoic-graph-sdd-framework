---
atom_family: SPEC
atom_id: AN-S-5415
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

query_logs

## Identity

```lean
import CompleteInventory

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint

def entryIdentity : EntryIdentity := ⟨.workbench, "query_logs", .apiGroup⟩
```

## Purpose

Read retained query attempts.

## Contract declaration

```lean
def entryContract := (apiGroup "query_logs" "Read retained query attempts." consoleLogEntries).members
```

## Solution declaration

```lean
def entrySolution := (apiGroup "query_logs" "Read retained query attempts." consoleLogEntries).solution
```

## Exact member refs

- [AN-S-5410@2-draft](AN-S-5410@2-draft-SPEC-ENTRY_MANIFEST--query-log-list.md) · query_log_list
- [AN-S-5411@2-draft](AN-S-5411@2-draft-SPEC-ENTRY_MANIFEST--query-log-get.md) · query_log_get
