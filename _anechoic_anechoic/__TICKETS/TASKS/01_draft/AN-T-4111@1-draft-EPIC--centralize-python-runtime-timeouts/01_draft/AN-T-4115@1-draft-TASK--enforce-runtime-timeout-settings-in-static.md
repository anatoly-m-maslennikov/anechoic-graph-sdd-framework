---
atom_family: TKT
atom_id: AN-T-4115
container:
  atom: AN-T-4111
priority: 2
context:
  template: task
  label: Task
state:
  status: draft
  version: 1
  updated_at: "2026-11-29T09:24:44.863665+00:00"
---
## Summary

Enforce runtime timeout settings in Static

## Acceptance

Implement the Policy with a Python AST check in the existing Static
suite. Bind the Policy to the check. Report ad-hoc timeout arguments,
deadline calculations, and Seed bypasses with path and line. Cover
representative violations, Seed calls, and excluded tests. The full
non-test Python scan must report zero findings.
