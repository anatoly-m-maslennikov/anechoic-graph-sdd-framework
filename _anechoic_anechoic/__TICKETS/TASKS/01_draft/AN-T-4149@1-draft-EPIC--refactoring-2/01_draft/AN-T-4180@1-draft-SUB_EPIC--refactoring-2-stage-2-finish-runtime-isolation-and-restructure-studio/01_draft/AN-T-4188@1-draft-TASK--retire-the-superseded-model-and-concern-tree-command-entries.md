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

## Validation flow

Follow Stage 2 [Spec validation and evidence](../../AN-T-4180@1-draft-SUB_EPIC--refactoring-2-stage-2-finish-runtime-isolation-and-restructure-studio.md#spec-validation-and-evidence).
Give AN0 the Spec pins and contradictions for review and correction.
Implement and validate against the Specs that AN0 reviewed or corrected.

Use the revised Manifests and compiled bindings to confirm that the
retired Concern Tree and Model entries and the legacy bridge have no callers
or grants. Use retained Model assembly, release image compilation and C93
Structure checks to verify the supported paths.

## Definition of Done

- Verify no callers or grants remain for the retired entries. Run Model assembly and Structure tests and verify the exact revised bindings.
- Exercise requests for the retired Model and Concern Tree entries and
  failures on retained paths. Verify one explicit error for each failed
  invocation and confirm that it ends without automatic retry or fallback.
- C63 Local Release succeeds for the exact candidate. Record the source identity and Release receipt in this Task.
