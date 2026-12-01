---
atom_family: TKT
atom_id: AN-T-4182
container:
  atom: AN-T-4180
priority: 2
context:
  template: task
  label: Task
state:
  status: draft
  version: 1
  updated_at: '2026-12-01T09:36:20.209556+00:00'
---
## Summary

Stage Project source facts and generations in DuckDB

## Work

Load Atom and Realization Graph source facts through RW in bounded batches. Store carrier paths and hashes, parsed rows and capture issues. Publish each completed staging scope and its generation and coverage together. Replace returned snapshots and the Beta Spec snapshot round trip with Project-scoped SQL reads.

Source Loaders can read their declared capture scope directly and
open disposable private DuckDB files for staging. Publish Project
rows only through RW.

## Definition of Done

- Verify the same source inventory, parsed data and diagnostics on full and incremental loads. Report foreground Ready and Archive completion separately. Verify offline changes and watcher add, edit, rename, move and delete.
- C63 Local Release succeeds for the exact candidate. Record the source identity and Release receipt in this Task.
