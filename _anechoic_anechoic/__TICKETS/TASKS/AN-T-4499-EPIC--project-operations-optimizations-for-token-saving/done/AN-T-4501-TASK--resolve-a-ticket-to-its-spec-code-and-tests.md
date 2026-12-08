---
atom_family: TKT
atom_id: AN-T-4501
container:
  atom: AN-T-4499
priority: 2
context:
  template: task
  label: Task
state:
  status: done
  version: 1
  updated_at: '2026-12-08T22:51:33.001731+00:00'
---

## Summary

Resolve a Ticket to its Spec code and tests

## Work

Return the owning Component, exact Active Spec revisions, bound endpoints, and matching code and tests. Use paths and source ranges with more detail available on demand. Show missing bindings explicitly.

## Evidence

Workbench `get_ticket_context` returns paged Ticket ownership, exact
Active Spec, declared endpoints, bindings, and test paths. The native
MCP stdio test verified discovery and the Ticket revision in the result.
The DuckDB fixture covers a nested Ticket and rejects stale pins.
