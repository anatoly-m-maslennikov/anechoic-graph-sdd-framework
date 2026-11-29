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
  updated_at: '2026-11-29T12:06:03+00:00'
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
