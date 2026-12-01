---
atom_family: TKT
atom_id: AN-T-4184
container:
  atom: AN-T-4180
priority: 2
context:
  template: task
  label: Task
state:
  status: draft
  version: 1
  updated_at: '2026-12-01T01:07:35.253741+00:00'
---
## Summary

Publish Project generations atomically and recover ingestion issues

## Work

Implement AN-T-4179 Publication and recovery. Publish the applicable Model, affected projections, graph data, findings and issue updates in one Project transaction. Preserve Current admission behavior, including retaining a valid Atom with a disallowed edge omitted and diagnosed. On abort, keep the previous admitted generation queryable and persist input issues or runtime diagnostics separately. Deduplicate active issues. Clear resolved issues or issues whose inputs a complete scan proves out of scope. Retain issues for uninspected paths.

## Definition of Done

- Use two Projects with overlapping Atom IDs and different Models. Verify successful publication with a rejected edge, an aborted refresh, unchanged retry, recovery, removal, move and incomplete scan. Verify that the second Project stays unchanged.
- C63 Local Release succeeds for the exact candidate. Record the source identity and Release receipt in this Task.
