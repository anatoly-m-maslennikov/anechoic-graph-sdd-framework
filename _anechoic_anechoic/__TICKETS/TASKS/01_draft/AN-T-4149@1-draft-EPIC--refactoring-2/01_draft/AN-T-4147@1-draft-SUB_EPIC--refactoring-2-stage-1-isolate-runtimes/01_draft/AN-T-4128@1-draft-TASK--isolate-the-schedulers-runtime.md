---
atom_family: TKT
atom_id: AN-T-4128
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

Isolate the Schedulers Runtime

## Work

Isolate C32 from every other Runtime in Stage 1. Declare its entry
point, state owner, named call contracts, layer and peer policy.

Preserve batch scheduling, workflow scheduling, and their results.
Use named interfaces for scheduled work in another Runtime.

## Definition of Done

- This Runtime builds and starts independently with zero
  cross-Runtime implementation imports or package dependencies.
- Its declared calls work across processes and preserve public
  behavior. AN-T-4141 verifies the realized call graph and peer policy.
- C63 Local Release succeeds on the exact Studio candidate. Record
  the candidate identity and Local Release receipt in this Task.

## Realization inventory

C32 groups the batch scheduler role C41 and workflow scheduler role
C42. The Studio ownership inventory has no executable paths for
these three declared Components. The scheduler claims and role
provider checks are formal witnesses.

Stage 1 records the reserved group as peer-closed at Layer 2.
The Manifest declares zero process entry points and zero runtime
state. All six formal Group Spec tests passed.

C63 Local Release remains pending on the sealed candidate.
