---
atom_family: TKT
atom_id: AN-T-4113
container:
  atom: AN-T-4111
priority: 2
context:
  template: task
  label: Task
state:
  status: draft
  version: 1
  updated_at: '2026-11-29T09:24:46.391604+00:00'
---
## Summary

Specify the Python runtime timeout Policy

## Acceptance

Write a Programmatic SWCS Policy. Every non-test Python site that sets
a timeout or deadline must call the Seed library, including sites that
apply the remaining time from a Seed deadline. Report missing or
undeclared keys and values that bypass the Seed.

Define the Static check’s scope. Preserve test-owned limits. Reconcile
startup and readiness behavior with AN-S-4731.
