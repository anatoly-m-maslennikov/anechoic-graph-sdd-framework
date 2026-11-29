---
atom_family: TKT
atom_id: AN-T-4120
container:
  atom: AN-T-4108
priority: 2
context:
  template: task
  label: Task
state:
  status: draft
  version: 1
  updated_at: '2026-11-29T14:24:53+00:00'
---

## Summary

Move all Programmatic Components under C15

## Work

Move the existing Programmatic Components and their owned subtrees
under C15 according to the Stage 1 tree. Update the affected Component
Manifests, package paths, imports and launch paths for the move.
Keep each Component ID and preserve its existing behavior.

## Definition of Done

- Component Structure and package discovery show the agreed tree.
- The moved Components build and their entry points resolve.
- C63 Local Release succeeds on the exact Studio candidate. Record
  the candidate identity and Local Release receipt in this Task.

## Verification

The Programmatic move is committed. Project Structure compilation with
Lean verification admitted all nine relocated Components under C15.
The Current MCP process answered Workbench SQL from the relocated
source closure. Release and launcher image identity checks passed.

C63 run `stage1-4120-registry` used source commit
`553903d09296f50fec6c834dff70cbac7903b509` in an isolated checkout.
It stopped at `validate_gate_inputs` with
`local-release-source-entry-unsafe`. The baseline `be9853a9d8` also
fails input validation and contains the same three tracked Godot
symbolic links under `ASSETS_C78/FAVICON/GODOT_PROJECT`.

The independent Static run also reproduced baseline failures,
including 3 Ruff complexity findings and 471 files requiring Ruff
formatting. This Task still requires a successful Local Release
receipt before the next Task starts.
