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
  status: draft
  version: 2
  updated_at: '2026-12-05T10:44:36.186734+00:00'
---
## Summary

workspaces

## Identity

```lean
import CompleteInventory

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint

def entryIdentity : EntryIdentity := ⟨.workbench, "workspaces", .apiGroup⟩
```

## Purpose

Manage Workspaces and Views.

## Contract declaration

```lean
def entryContract := (apiGroup "workspaces" "Manage Workspaces and Views." consoleWorkspaceEntries).members
```

## Solution declaration

```lean
def entrySolution := (apiGroup "workspaces" "Manage Workspaces and Views." consoleWorkspaceEntries).solution
```

## Exact member refs

- [AN-S-5395@2-draft](AN-S-5395@2-draft-SPEC-ENTRY_MANIFEST--workspace-open.md) · workspace_open
- [AN-S-5396@2-draft](AN-S-5396@2-draft-SPEC-ENTRY_MANIFEST--workspace-list.md) · workspace_list
- [AN-S-5397@2-draft](AN-S-5397@2-draft-SPEC-ENTRY_MANIFEST--workspace-get.md) · workspace_get
- [AN-S-5398@2-draft](AN-S-5398@2-draft-SPEC-ENTRY_MANIFEST--view-create.md) · view_create
- [AN-S-5399@2-draft](AN-S-5399@2-draft-SPEC-ENTRY_MANIFEST--view-duplicate.md) · view_duplicate
- [AN-S-5400@2-draft](AN-S-5400@2-draft-SPEC-ENTRY_MANIFEST--view-list.md) · view_list
- [AN-S-5401@2-draft](AN-S-5401@2-draft-SPEC-ENTRY_MANIFEST--view-get.md) · view_get
- [AN-S-5402@2-draft](AN-S-5402@2-draft-SPEC-ENTRY_MANIFEST--view-update.md) · view_update
- [AN-S-5403@2-draft](AN-S-5403@2-draft-SPEC-ENTRY_MANIFEST--view-focus.md) · view_focus
- [AN-S-5404@2-draft](AN-S-5404@2-draft-SPEC-ENTRY_MANIFEST--view-rename.md) · view_rename
- [AN-S-5405@2-draft](AN-S-5405@2-draft-SPEC-ENTRY_MANIFEST--view-remove.md) · view_remove
