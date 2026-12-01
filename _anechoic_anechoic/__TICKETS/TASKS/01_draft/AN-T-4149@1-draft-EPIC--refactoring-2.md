---
atom_family: TKT
atom_id: AN-T-4149
container:
  component: C14
priority: 2
context:
  template: task
  label: Epic
state:
  status: draft
  version: 1
  updated_at: '2026-12-01T14:13:29.391347+00:00'
---

## Summary

Refactoring 2

## Objective

Refactor Studio's Programmatic Components in stages. Give each Runtime
a clear purpose, a call contract and an independent implementation.

## Stages

1. **AN-T-4147 · Refactoring 2 stage 1 - isolate runtimes.** Group
   the existing Programmatic Components under C15, declare their
   boundaries, and remove imports between Runtime implementations.
2. **AN-T-4180 · Refactoring 2 stage 2 - finish runtime isolation and
   restructure Studio.** Complete the carried-over work and apply the
   boundaries and Project database design in AN-T-4148 and AN-T-4179.

3. **AN-T-4198 · Refactoring 2 stage 3 - stabilize Project identity.**
   Introduce stable Project Manifest IDs and allow different Projects
   to share an Atom prefix.

Require a successful C63 Local Release for each Task. Review the next
Task after verifying the current Task's receipt.
