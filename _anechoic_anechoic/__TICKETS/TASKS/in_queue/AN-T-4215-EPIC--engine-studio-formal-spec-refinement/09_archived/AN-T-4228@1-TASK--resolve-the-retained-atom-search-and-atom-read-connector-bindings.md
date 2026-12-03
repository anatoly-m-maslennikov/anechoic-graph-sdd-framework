---
atom_family: TKT
atom_id: AN-T-4228
container:
  atom: AN-T-4215
priority: 2
context:
  template: task
  label: Task
state:
  status: archived
  version: 1
  updated_at: '2026-12-03T16:04:52.488793+00:00'
---
## Summary

Resolve the retained Atom Search and Atom Read connector bindings

## Finding

AN-S-3053@9 reserves C17 without executable entries. AN-S-2405@26 and AN-S-2406@26 keep the canonical ATOM_SEARCH and ATOM_READ carriers at their former Framework Engine locations. AN-S-2477@28 separately requires a root-bound Subject lookup delivery. AN-S-283@23 describes the Atom Read contract without asserting an admitted MCP route. The accepted Component Specs reviewed at 34ff806b do not identify the active provider and exact binding for each retained delivery.

## Done when

Confirm the named provider and exact current binding for each retained operation, or retire a locator after the governing retirement identifies it as superseded. Keep the common logical connector contract and the distinct read-only Subject lookup exception. Preserve C17's declared reservation unless the Operator separately admits an executable Component. Do not infer MCP registration or introduce a transport, mutation grant, or new operation from a legacy locator.