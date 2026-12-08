---
atom_family: TKT
atom_id: AN-T-4227
container:
  atom: AN-T-4215
priority: 2
context:
  template: task
  label: Task
state:
  status: in_queue
  version: 1
  updated_at: '2026-12-03T15:54:01.467000+00:00'
---
## Summary

Separate success and failure in the native lifecycle workflow

## Finding

AN-S-3364@6 sends lifecycle_result to reported when the trace kind is output. The lifecycle_error guard in the same state also accepts an output with outcome failed. A failed payload therefore satisfies both guards. Lean verified this against the exact Spec predicates from accepted 34ff806b. This evidence concerns the declared guards.

## Done when

On the accepted retained lifecycle boundary, make success and failure outcomes disjoint. Define the accepted result outcomes from the governing interface and show that a failed trace cannot satisfy the result guard. Preserve the one-error rule, existing effect receipts, and the ordered AN-T-4191 retirement. Coordinate the exact Solution link with AN-T-4218. If the workflow is retired, verify that the superseding workflow has a disjoint failure path and retire this obsolete claim.