---
atom_family: TKT
atom_id: AN-T-4502
container:
  atom: AN-T-4506
priority: 2
context:
  template: task
  label: Task
state:
  status: draft
  version: 1
  updated_at: '2026-12-08T21:02:15.643854+00:00'
---

## Summary

Pilot IDE Find References and Rename Symbol

## Work

Start with one package. Resolve the symbol from its definition location.
Preview updates to declarations, imports, re-exports, and resolved uses.
Report dynamic references and affected Spec endpoints for review.

## Acceptance

A same-named unrelated symbol keeps its name. A dynamic reference remains
unresolved. Focused tests verify the applied rename.
