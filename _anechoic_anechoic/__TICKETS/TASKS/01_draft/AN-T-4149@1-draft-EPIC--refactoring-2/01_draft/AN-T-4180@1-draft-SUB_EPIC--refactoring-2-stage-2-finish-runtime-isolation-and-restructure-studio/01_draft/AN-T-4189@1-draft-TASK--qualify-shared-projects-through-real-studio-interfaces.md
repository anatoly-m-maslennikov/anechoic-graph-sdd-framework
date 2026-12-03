---
atom_family: TKT
atom_id: AN-T-4189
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

Qualify shared Projects through real Studio interfaces

## Work

- Keep Dev Canary in DevOps Test Gates.
- Run the real MCP host on two temporary Projects in the same runtime and test selection, isolation and watcher visibility.
- Have DevOps Release qualify the API Backend and MCP through their declared interfaces.
- Move the previous-image Model parity check to those interfaces when supported predecessors expose the selected Claim filenames and source hashes.

## Validation flow

Follow Stage 2 [Spec validation and evidence](../../AN-T-4180@1-draft-SUB_EPIC--refactoring-2-stage-2-finish-runtime-isolation-and-restructure-studio.md#spec-validation-and-evidence).
Give AN0 the Spec pins and contradictions for review and correction.
Implement and validate against the Specs that AN0 reviewed or corrected.

Use the local two-Project Dev Canary to check MCP selection, isolation
and watcher visibility. Keep its evidence separate from packaged API
Backend and MCP qualification and same-frozen-source Model parity. Preserve
previous-image compatibility until the interface supplies equivalent evidence.

## Definition of Done

- Run the local two-Project canary without an image. Verify the packaged interface and same-frozen-source Model parity, preserving previous-image compatibility until the API supplies equivalent evidence.
- For each exercised failure through the local two-Project MCP canary or
  the packaged API Backend and MCP routes, record one explicit error and
  verify that the invocation ends without automatic retry or fallback to
  another Project, route or image.
- C63 Local Release succeeds for the exact candidate. Record the source identity and Release receipt in this Task.
