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
  status: draft
  version: 1
  updated_at: '2026-12-08T21:38:20.984745+00:00'
---

## Summary

Resolve a Ticket to its Spec code and tests

## Work

Return the owning Component, exact Active Spec revisions, bound endpoints, and matching code and tests. Use paths and source ranges with more detail available on demand. Show missing bindings explicitly.

## Evidence

Workbench `get_ticket_context` resolves Ticket containment and returns paged Component, Active Spec, endpoint, binding, and test evidence. The DuckDB fixture covers a nested Ticket and rejects stale pins. Live MCP routing remains unverified.
