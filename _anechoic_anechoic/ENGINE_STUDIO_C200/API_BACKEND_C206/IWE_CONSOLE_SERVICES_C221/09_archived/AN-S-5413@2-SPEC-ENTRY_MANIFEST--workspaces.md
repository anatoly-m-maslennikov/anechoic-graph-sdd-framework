---
atom_family: SPEC
atom_id: AN-S-5413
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

workspaces

## Purpose

Manage Workspaces and Views.

## Identity

```lean
import CompleteInventory

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint

def entryIdentity : EntryIdentity := ⟨.workbench, "workspaces", .apiGroup⟩
```

## Contract

```lean
def entryContract := (apiGroup "workspaces" "Manage Workspaces and Views." consoleWorkspaceEntries).members
```

## Solution

```lean
def entrySolution := (apiGroup "workspaces" "Manage Workspaces and Views." consoleWorkspaceEntries).solution
```
