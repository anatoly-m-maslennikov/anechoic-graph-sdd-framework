---
atom_family: TKT
atom_id: AN-T-4228
container:
  atom: AN-T-4215
priority: 2
context:
  template: task
  label: Task
relations:
  IS_REPLACEMENT_FOR:
  - AN-T-4228@1
state:
  status: in_queue
  version: 2
  updated_at: '2026-12-03T16:33:30.899752+00:00'
---
## Summary

Resolve the retained Atom Search and Atom Read connector bindings

## Finding

AN-S-3053@9 reserves C17 without executable entries. AN-S-2405@26 and AN-S-2406@26 keep the canonical ATOM_SEARCH and ATOM_READ carriers at their former Framework Engine locations. AN-S-2477@28 separately requires a root-bound Subject lookup delivery. AN-S-283@23 describes the Atom Read contract without asserting an admitted MCP route. The accepted Component Specs reviewed at 34ff806b do not identify the active provider and exact binding for each retained delivery.

## Operator decision

Remove the dedicated Subject lookup from the Tool scope. The Atom Lifecycle Tools create and update Atom revisions, allocate or preserve Atom IDs, and apply admitted Status changes.

## Done when

Retire the dedicated Atom Search Subject lookup and reconcile its governing Spec clauses and delivery locators, including AN-S-2477@28 and the corresponding exception in AN-S-2478@16. Check the remaining Atom Search and Atom Read bindings against their separately admitted owners before retaining or retiring those locators. Preserve C17's declared reservation. Keep the change in the owning review and retirement order.