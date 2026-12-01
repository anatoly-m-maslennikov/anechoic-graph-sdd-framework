---
atom_family: TKT
atom_id: AN-T-4177
container:
  atom: AN-T-4173
priority: 2
context:
  template: task
  label: Task
state:
  status: "in_queue"
  version: 1
  updated_at: "2026-11-30T21:35:50.835523+00:00"
---
## Summary

Implement and verify the Atom lifecycle Adapters and Tools

## Work

Implement the three L1 Adapters and both L2 Tools against the reviewed Solution and Manifests.

Verify import boundaries, equivalent exact selections in both read modes, allowed read-only database access, and zero database writes. Test the full SPEC and Ticket transition matrix, Draft editing, independent Copy, concurrency, collision handling, and recovery from partial file effects. Read back all affected carriers.

Record timing on a production-sized Project with the existing lifecycle benchmark. Complete the direct Tool checks before backend wiring.

## Depends on

AN-T-4176
