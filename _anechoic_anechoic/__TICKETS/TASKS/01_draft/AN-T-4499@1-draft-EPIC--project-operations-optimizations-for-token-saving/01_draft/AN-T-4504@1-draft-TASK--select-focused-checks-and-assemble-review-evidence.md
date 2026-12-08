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
  status: draft
  version: 1
  updated_at: '2026-12-08T21:38:20.984745+00:00'
---

## Summary

Select focused checks and assemble review evidence

## Work

Use the diff and Realization Graph to select checks for the edit loop. Report changed Spec clauses, evidence, and unverified obligations. Keep the full Release gates.

## Evidence

Workbench `get_change_context` returns Active Spec pins and test candidates for changed paths and direct import callers. It reports missing binding or test edges and paths the graph cannot resolve. The result supports focused review and keeps Release qualification separate.
