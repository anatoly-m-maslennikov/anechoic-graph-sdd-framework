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
  status: archived
  version: 2
  updated_at: '2026-12-05T10:44:36.186734+00:00'
---

## Summary

query_logs

## Purpose

Read retained query attempts.

## Identity

```lean
import CompleteInventory

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint

def entryIdentity : EntryIdentity := ⟨.workbench, "query_logs", .apiGroup⟩
```

## Contract

```lean
def entryContract := (apiGroup "query_logs" "Read retained query attempts." consoleLogEntries).members
```

## Solution

```lean
def entrySolution := (apiGroup "query_logs" "Read retained query attempts." consoleLogEntries).solution
```
