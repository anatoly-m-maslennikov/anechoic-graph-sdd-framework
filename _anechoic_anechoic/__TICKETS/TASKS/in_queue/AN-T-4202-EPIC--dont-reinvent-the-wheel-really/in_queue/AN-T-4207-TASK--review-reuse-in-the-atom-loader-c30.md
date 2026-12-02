---
atom_family: TKT
atom_id: AN-T-4207
container:
  atom: AN-T-4202
priority: 2
context:
  template: task
  label: Task
state:
  status: in_queue
  version: 1
  updated_at: '2026-12-01T21:57:40.033199+00:00'
---
## Summary

Review reuse in the Atom loader C30

## Work

Review the existing Rust `notify` watcher and DuckDB Appender. Compare a maintained debouncer with the current rename and batching logic. Identify what can be shared with Source Capture through the AN-T-4200 watcher.

Check add, edit, rename, move, delete, exclusions, and restart reconciliation across two mounted Projects. Preserve Atom admission, diagnostics, and staging. Record the proposed change to the Spec that owns the Atom loader.

## Done when

AN-S-5255 records the decision, the code that reuse could remove, the evidence, and the proposed Component Spec change. Give a concrete reason if keeping the current implementation is the better fit.
