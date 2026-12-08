---
atom_family: TKT
atom_id: AN-T-4223
container:
  atom: AN-T-4215
priority: 2
context:
  template: task
  label: Task
state:
  status: canceled
  version: 1
  updated_at: '2026-12-02T22:38:36+00:00'
---
## Summary

Correct C111 revision allocation

## Finding

AN-S-5254@1-draft says to allocate the next occupied Version. AN-T-4172@1 requires the highest occupied Version plus one for the same Atom ID across all Statuses.

## Done when

Bind the corrected C111 Solution. Its Lean claim must show that the allocated Version is fresh for every supplied set of occupied Versions.

## Review boundary

Review C111 Atom Lifecycle Tools (Beta) using specification inputs only.
A proposed AN-S-5250@2-draft and AN-S-5254@2-draft pair was prepared from
candidate `9c5e857af4a210820a3ab3686c84ca1118886282`. Confirm the target
lineage before adopting the pair.
