---
atom_family: TKT
atom_id: AN-T-4178
container:
  atom: AN-T-4173
priority: 2
context:
  template: task
  label: Task
state:
  status: "in_queue"
  version: 1
  updated_at: "2026-11-30T21:37:41.632315+00:00"
---
## Summary

Wire the new Atom lifecycle Tools into the backend

## Work

After the direct Tool checks pass, connect the new Tools to the existing backend lifecycle entry points. Use the global runtime setting for Atom read mode and pass the required runtime inputs through the backend.

Map the Ticket Status rename in one pass. Old Backlog becomes In Queue. Old In Queue becomes Active. Check existing backend and MCP callers against the new Contracts. Define how the backend can restore the prior routing if verification fails.

Verify all supported operations end to end through the backend and MCP, including exact file and receipt agreement. Verify the packaged runtime before switching production traffic.

## Depends on

AN-T-4177
