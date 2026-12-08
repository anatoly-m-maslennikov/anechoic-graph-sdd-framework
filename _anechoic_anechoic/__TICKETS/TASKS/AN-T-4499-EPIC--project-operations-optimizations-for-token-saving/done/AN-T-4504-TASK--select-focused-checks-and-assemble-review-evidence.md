---
atom_family: TKT
atom_id: AN-T-4504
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

Select focused checks and assemble review evidence

## Work

Use the diff and Realization Graph to select checks for the edit loop. Report changed Spec clauses, evidence, and unverified obligations. Keep the full Release gates.

## Evidence

Workbench `get_change_context` reports changed Spec references,
resolved import source lines, exact Active pins, test candidates, and
missing graph evidence. The native MCP stdio test verifies the route.
Focused checks do not change the required Release gates.
