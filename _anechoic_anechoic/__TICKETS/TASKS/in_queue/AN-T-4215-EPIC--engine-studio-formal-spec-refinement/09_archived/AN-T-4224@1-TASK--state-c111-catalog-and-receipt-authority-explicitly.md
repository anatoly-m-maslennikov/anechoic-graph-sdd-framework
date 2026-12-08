---
atom_family: TKT
atom_id: AN-T-4224
container:
  atom: AN-T-4215
priority: 2
context:
  template: task
  label: Task
state:
  status: archived
  version: 1
  updated_at: '2026-12-02T22:38:36+00:00'
---
## Summary

State C111 catalog and receipt authority explicitly

## Finding

AN-S-5250@1-draft and AN-S-5254@1-draft leave the Current and selected catalog paths ambiguous and leave the C111 owner implicit. The C111 Manifest still lists retired C91 in two exports on the accepted design line.

## Done when

State the C116 Current lease and C45 selected-host admission separately. Require exact Runtime and Project binding. Admit only C111's catalog and exact path grant in selected mode. Keep source and publication receipts separate and remove the obsolete C91 entries on the target line.

## Review boundary

Review C111 Atom Lifecycle Tools (Beta) using specification inputs only.
A proposed AN-S-5250@2-draft and AN-S-5254@2-draft pair was prepared from
candidate `9c5e857af4a210820a3ab3686c84ca1118886282`. Confirm the target
lineage before adopting the pair.
