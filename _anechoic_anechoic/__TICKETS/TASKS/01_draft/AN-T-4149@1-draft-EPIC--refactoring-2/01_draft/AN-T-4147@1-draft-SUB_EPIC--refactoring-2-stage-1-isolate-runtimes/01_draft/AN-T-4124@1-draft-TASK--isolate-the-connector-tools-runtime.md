---
atom_family: TKT
atom_id: AN-T-4124
container:
  atom: AN-T-4147
priority: 2
context:
  template: task
  label: Task
state:
  status: draft
  version: 1
  updated_at: '2026-11-29T15:01:28+00:00'
---

## Summary

Isolate the Connector Tools Runtime

## Work

Isolate C17 from every other Runtime in Stage 1. Declare its entry
point, state owner, named call contracts, layer and peer policy.

Expose the current Connector Tool operations through their declared
interface and preserve the request and result contracts.

## Current boundary

C17 reserves the connector storage contract from AN-S-2471@14.
There is no executable C17 Package in Programmatic and no
Connector Tools entry in the Studio tool catalog. Stage 1 assigns
Runtimes to executable Components. C17 remains a reserved,
peer-open Component at layer 2 under C15.

AN-S-3053@7 has empty code imports, exports, server entry points,
and state access. AN-S-3056@72 keeps native lifecycle operations
with C16. AN-S-2481@26 keeps target selection and sequencing with C18.

The Spec Engine accepted the C17 group contract with zero roles
and zero entries. The catalog still exposes the lifecycle operations.
The Local Release receipt is pending.

## Definition of Done

- The Manifest declares the reserved boundary. C17 has zero
  executable imports, dependencies, entry points, and runtime state.
- The existing lifecycle calls preserve their public contracts.
  AN-T-4141 verifies the realized call graph and peer policy.
- C63 Local Release succeeds on the exact Studio candidate. Record
  the candidate identity and Local Release receipt in this Task.
