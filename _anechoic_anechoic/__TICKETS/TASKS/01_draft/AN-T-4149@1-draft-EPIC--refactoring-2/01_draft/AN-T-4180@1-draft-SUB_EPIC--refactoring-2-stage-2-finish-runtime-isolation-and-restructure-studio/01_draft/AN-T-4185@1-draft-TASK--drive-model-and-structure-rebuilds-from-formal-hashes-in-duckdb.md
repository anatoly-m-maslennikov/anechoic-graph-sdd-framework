---
atom_family: TKT
atom_id: AN-T-4185
container:
  atom: AN-T-4180
priority: 2
context:
  template: task
  label: Task
state:
  status: draft
  version: 1
  updated_at: '2026-12-01T01:11:20.269778+00:00'
---
## Summary

Drive Model and Structure rebuilds from formal hashes in DuckDB

## Work

Expose formal section hashes in DuckDB views. Every 100 ms the Orchestrator compares them with the last successfully applied hashes in ops. Call C51 or C93 on new, changed or removed inputs. Rebuilders read one committed input generation and publish the output and applied hash together. Publish typed Model, templates, Status rules and Structure for lifecycle reads. Check and apply required folder renames through the Component lifecycle Tool before marking the Structure hash applied.

## Definition of Done

- Verify that prose edits skip rebuilds, formal edits trigger the relevant job, and stale or failed work preserves the previous result. Verify restart, removal and retry after an already-applied folder rename.
- C63 Local Release succeeds for the exact candidate. Record the source identity and Release receipt in this Task.
