---
atom_family: TKT
atom_id: AN-T-4511
container:
  atom: AN-T-4499
priority: 2
context:
  template: task
  label: Task
state:
  status: in_queue
  version: 1
  updated_at: '2026-12-08T23:30:47.245421+00:00'
---

## Summary

Measure token savings from Workbench context and Component moves

## Work

Compare normal repository search and manual edits with the Workbench
`get_ticket_context` and `get_change_context` queries and the Component
move tool. Use representative Project tasks and a pinned revision.

## Acceptance

Use the same task, model settings, and acceptance checks in each pair.
Report input tokens, cached input, output tokens, tool calls, elapsed time,
and acceptance. Report the token difference for each workflow and retain
failed runs. Keep these results separate from the compact QA trial.
