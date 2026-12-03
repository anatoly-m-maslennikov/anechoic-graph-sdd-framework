---
atom_family: TKT
atom_id: AN-T-4191
container:
  atom: AN-T-4180
priority: 2
context:
  template: task
  label: Task
state:
  status: draft
  version: 1
  updated_at: '2026-12-01T09:15:06.086778+00:00'
---
## Summary

Retire legacy Atom lifecycle tools and superseded Single Actions

## Work

- Trace legacy Atom lifecycle entries to their MCP, API Backend, Console, Release, and automation callers. Move required operations to Create Update Atom and Change Atom Status, then remove the old entries and bridges that no other caller uses.
- Review the other C31 Single Actions. Remove a tool when it has no required callers or when a supported entry preserves its behavior. Record which tools remain and why.
- Update affected tool catalogs, Component Manifests, bindings, documentation, and tests. Keep existing file operations and validation available through supported owners.

## Validation flow

Follow Stage 2 [Spec validation and evidence](../../AN-T-4180@1-draft-SUB_EPIC--refactoring-2-stage-2-finish-runtime-isolation-and-restructure-studio.md#spec-validation-and-evidence).
Give AN0 the Spec pins and contradictions for review and correction.
Implement and validate against the Specs that AN0 reviewed or corrected.

Trace each retired entry from its callers to the revised catalogs, bindings
and grants. Exercise the supported MCP and Console operations, including Task
creation under a Draft Epic with no Current revision. Read the published
result through Workbench SQL.

## Definition of Done

- The public catalogs expose both direct lifecycle tools and omit retired entries. Source and Manifest checks find no callers or grants for retired entries.
- MCP and Console tests cover the supported lifecycle operations. Include creating a Task under a Draft Epic with no Current revision. Verify published results through Workbench SQL.
- For each exercised failure of Create Update Atom or Change Atom Status
  through MCP or Console, verify one explicit error and confirm that the
  invocation ends without automatic retry or fallback to a legacy tool or
  another route. Preserve existing file and publication safeguards.
- C63 Local Release succeeds for the exact candidate. Record the source identity and release receipt in this Task.
