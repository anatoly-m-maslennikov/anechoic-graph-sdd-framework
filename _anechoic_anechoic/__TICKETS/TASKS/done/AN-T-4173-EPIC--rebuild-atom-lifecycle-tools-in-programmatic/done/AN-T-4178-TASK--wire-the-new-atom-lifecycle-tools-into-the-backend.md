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
  status: done
  version: 1
  updated_at: '2026-11-30T21:37:41.632315+00:00'
---
## Summary

Wire the new Atom lifecycle Tools into the backend

## Work

After the direct Tool checks pass, connect the new Tools to the existing backend lifecycle entry points. Use the global runtime setting for Atom read mode and pass the required runtime inputs through the backend.

Map the Ticket Status rename in one pass. Old Backlog becomes In Queue. Old In Queue becomes Active. Check existing backend and MCP callers against the new Contracts. Define how the backend can restore the prior routing if verification fails.

Verify all supported operations end to end through the backend and MCP, including exact file and receipt agreement. Verify the packaged runtime before switching production traffic.

## Depends on

AN-T-4177

## Completion Evidence

Both packaged MCP entry points use the C43 Backend and C59 Kernel. Native MCP stdio verified file receipts in filesystem and database modes. The migration changed 50 Backlog Tickets to In Queue and 339 In Queue Tickets to Active. A repeat had zero effects. AN-T-4172 records the pre-cutover rollback method. Code is in eaa895f40e.
