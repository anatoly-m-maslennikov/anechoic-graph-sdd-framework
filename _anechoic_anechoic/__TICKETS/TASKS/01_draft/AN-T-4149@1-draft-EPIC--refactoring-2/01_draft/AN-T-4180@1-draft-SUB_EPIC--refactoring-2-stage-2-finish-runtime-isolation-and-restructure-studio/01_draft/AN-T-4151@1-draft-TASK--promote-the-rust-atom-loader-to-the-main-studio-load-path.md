---
atom_family: TKT
atom_id: AN-T-4151
container:
  atom: AN-T-4180
priority: 2
context:
  template: task
  label: Task
state:
  status: draft
  version: 1
  updated_at: '2026-12-01T00:57:52.567652+00:00'
---

## Summary

Promote the Rust Atom Loader to the main Studio load path

## Work

Use the existing Rust Atom Loader on Studio's main Atom load path
through the C30 boundary. Use the parity and Workbench readiness
criteria in AN-T-4153. Keep the existing Graph flow for this checkpoint.

## Definition of Done

- Main-path startup and incremental loads use the Rust Atom Loader.
- Workbench queries and source errors match the expected Atom results.
- The Atom Loader starts independently and has zero implementation
  imports into another Runtime. Existing Graph behavior passes its checks.
- C63 Local Release succeeds on the exact Studio candidate. Record
  the candidate identity and Local Release receipt in this Task.
