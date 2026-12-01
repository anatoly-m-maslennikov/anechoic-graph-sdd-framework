---
atom_family: TKT
atom_id: AN-T-4188
container:
  atom: AN-T-4180
priority: 2
context:
  template: task
  label: Task
state:
  status: draft
  version: 1
  updated_at: '2026-12-01T01:23:25.322990+00:00'
---
## Summary

Retire the superseded Model and Concern Tree command entries

## Work

- Apply the reviewed removals of the standalone Concern Tree CLI and legacy generate_model CLI with its C16 legacy_model_io bridge.
- Update the exact Component Manifests and affected bindings.
- Retain admitted Model compilation, release image Model compilation and the C93 Structure APIs.

## Definition of Done

- Verify no callers or grants remain for the retired entries. Run Model assembly and Structure tests and verify the exact revised bindings.
- C63 Local Release succeeds for the exact candidate. Record the source identity and Release receipt in this Task.
