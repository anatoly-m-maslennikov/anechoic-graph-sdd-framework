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
  updated_at: '2026-12-01T17:43:16+00:00'
---
## Summary

Retire legacy Atom lifecycle tools and superseded Single Actions

## Work

- Trace legacy Atom lifecycle entries to their MCP, API Backend, Console, Release, and automation callers. Move required operations to Create Update Atom and Change Atom Status, then remove the old entries and bridges that no other caller uses.
- Review the other C31 Single Actions. Remove a tool when it has no required callers or when a supported entry preserves its behavior. Record which tools remain and why.
- Update affected tool catalogs, Component Manifests, bindings, documentation, and tests. Keep existing file operations and validation available through supported owners.

## Cutover record

- MCP, standalone and shared API Backend, the Console, and the Dev E2E canary use Create Update Atom and Change Atom Status. The private lifecycle mutation route and its C69 and C31 workers are retired.
- C37 retains its Entity Tree, Contract Graph, and Subject Projections CLI tools under AN-S-2468@20. C35 retains validation and declaration compilation for the existing compiler and test callers.
- The disposable MCP checks verified the exact owner, Status, and Version of a Task created under a Draft-only Epic in both read modes. A separate check verified a Current Work Log edit kept its path and Version. The replacement test verified a Current predecessor when the same Version also had a Draft.
- The replacement check used the earlier compatibility path. Under
  AN-S-5255, an unqualified ID and Version shared by a Draft and
  Current revision returns ambiguity. An internal exact binding
  can still identify the Current predecessor.
- Closure requires AN-T-4188 integration and the C63 receipt for the
  exact release candidate. AN-T-4198 and AN-T-4199 track qualification
  of the compiled Occurrent Model and the updated Tool semantics.

## Definition of Done

- The public catalogs expose both direct lifecycle tools and omit retired entries. Source and Manifest checks find no callers or grants for retired entries.
- MCP and Console tests cover the supported lifecycle operations. Include creating a Task under a Draft Epic with no Current revision. Verify published results through Workbench SQL.
- C63 Local Release succeeds for the exact candidate. Record the source identity and release receipt in this Task.
