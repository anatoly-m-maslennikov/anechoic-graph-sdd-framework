---
atom_family: TKT
atom_id: AN-T-4158
container:
  atom: AN-T-4156
priority: 2
context:
  template: task
  label: Task
state:
  status: "in_queue"
  version: 1
  updated_at: "2026-11-30T13:24:42.846556+00:00"
---
## Summary

Stabilize the Console Builder Run canary

## Work

Trace the intermittent edited_run failure to the app or the test observer. Check event ordering at the point the app consumes the response. Preserve the query identity, display, and ordering assertions. Keep failed-case-only continuation. Compare one and two Workspace browser workers with Project-wide cases serial.

## Acceptance

Repeat edited_run with the full browser suite and verify the existing wrong-revision and wrong-query controls. Record the results and wall time for both worker counts on the same sealed inputs.

## Evidence

The same case stopped four Stage 1 runs. One focused continuation reran it in 10.7s.