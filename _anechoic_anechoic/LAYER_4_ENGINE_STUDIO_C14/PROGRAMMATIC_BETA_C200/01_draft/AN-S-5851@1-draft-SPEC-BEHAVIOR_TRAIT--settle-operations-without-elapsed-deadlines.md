---
atom_family: SPEC
atom_id: AN-S-5851
container:
  component: C200
tier: 2
context:
  template: behavior_trait
  viewpoint: SWE
state:
  status: draft
  version: 1
  updated_at: '2026-12-13T16:08:09.675877+00:00'
---

## Summary

Settle operations without elapsed deadlines

## Purpose

Do not end an operation merely because a time budget elapsed. Use a declared
completion event or explicit cancellation. An expiry or resource stop
follows its own authority and does not establish success or rollback.

## Formal Trait

```lean
import FormalSpecBackend

namespace FormalSpec

def permits_without_elapsed_timeout (mechanism : OperationMechanism) : Prop :=
  mechanism ≠ .elapsed_operation_deadline

end FormalSpec
```
