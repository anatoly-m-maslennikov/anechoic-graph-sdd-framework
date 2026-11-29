---
atom_family: TKT
atom_id: AN-T-4121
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

Promote the Rust Atom Loader to the main Studio load path

## Work

Use the existing Rust Atom Loader on Studio's main Atom load path
through the C30 boundary. Use the parity and Workbench readiness
criteria in AN-T-4107. Keep the Realization Graph flow in Python.

## Definition of Done

- Main-path startup and incremental loads use the Rust Atom Loader.
- Workbench queries and source errors match the expected Atom results.
- The Atom Loader starts independently and has zero implementation
  imports into another Runtime. The Python Realization Graph flow passes
  its existing checks.
- C63 Local Release succeeds on the exact Studio candidate. Record
  the candidate identity and Local Release receipt in this Task.
