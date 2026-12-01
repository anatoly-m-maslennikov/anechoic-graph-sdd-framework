---
atom_family: TKT
atom_id: AN-T-4140
container:
  atom: AN-T-4180
priority: 2
context:
  template: task
  label: Task
state:
  status: draft
  version: 1
  updated_at: '2026-12-01T00:57:52.567652+00:00'
---

## Summary

Move the Realization Graph to Rust and add the Call Graph

## Work

Complete the C61 Rust path from AN-T-4143 and make it the Studio
Realization Graph producer. Reuse staged source facts and preserve
the current import and realization contracts.

Add a Call Graph with stable caller and target identities, call
site, Runtime and interface when known, and resolution status.
Use explicit Runtime boundary calls and supported static source
evidence. Keep dynamic and ambiguous targets unresolved.

## Definition of Done

- Rust produces the published graph through the existing Studio
  entry point. Full and incremental SQL results, diagnostics, and
  incomplete-build behavior match the applicable graph contract.
- The Call Graph shows known boundary calls and unresolved call
  sites. Call evidence resolves to the admitted Runtime Model.
- C63 Local Release succeeds on the exact Studio candidate. Record
  the candidate identity and Local Release receipt in this Task.
