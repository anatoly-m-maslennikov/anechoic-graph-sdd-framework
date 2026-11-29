---
atom_family: TKT
atom_id: AN-T-4104
container:
  atom: AN-T-4100
priority: 2
context:
  template: task
  label: Task
state:
  status: draft
  version: 1
  updated_at: '2026-11-28T17:33:06+00:00'
---
## Summary

Compile keyword-only Model declarations

## Acceptance

Extend the existing Formal Model Engine to normalize `primary_entity`, `property`, `relation`, `axis`, and `set_axis_branch`. Check that the base classes and functions exposed by the eDSL Manifests match what the compiler supports.

Enforce the `primary_entity` claim about allowed Manifest content. Reject formal entries outside its allowed fields, unresolved stable ID paths, and property references outside the identity path. Test rejection of positional arguments, unknown bearers, invalid values, and conflicting assignments. Preserve existing admission while the sources migrate.
