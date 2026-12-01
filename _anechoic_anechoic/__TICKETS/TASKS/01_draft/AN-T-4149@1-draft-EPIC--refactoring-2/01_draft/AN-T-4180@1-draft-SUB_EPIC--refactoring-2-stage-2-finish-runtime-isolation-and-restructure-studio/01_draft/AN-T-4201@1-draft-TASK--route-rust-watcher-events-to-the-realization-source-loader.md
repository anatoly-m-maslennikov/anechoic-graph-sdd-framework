---
atom_family: TKT
atom_id: AN-T-4201
container:
  atom: AN-T-4180
priority: 2
context:
  template: task
  label: Task
state:
  status: draft
  version: 1
  updated_at: '2026-12-01T15:04:28.954707+00:00'
---
## Summary

Route Rust watcher events to the Realization source loader

## Work

Use the same watcher introduced by AN-T-4200. Add the Realization scope to the existing C45 dispatch. Call the current Python Realization source loader and keep its staged facts and RW contract. Reuse the existing Rust capture helpers that the Python loader calls.

Route a batch to each applicable loader once. Preserve code changes, rename and move pairs, trace updates, and relevant Component and binding changes. Coalesce repeated events without losing source coverage. Use AN-T-4183 through AN-T-4185 for downstream publication and derived database work.

## Definition of Done

- On host and in the packaged runtime, show both loaders using the same Rust watcher. Verify Atom-only, Realization-only and mixed batches.
- Verify creation, edits, renames, moves and deletion through Realization staging. Verify recovery after restart or missed events, and isolation between two Projects.
- Record the exact source and successful C63 Local Release receipt.
