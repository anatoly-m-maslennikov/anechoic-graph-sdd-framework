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
  status: active
  version: 1
  updated_at: '2026-12-19T11:44:07Z'
---

## Summary

Settle operations without elapsed deadlines

## Claim

Do not end an operation merely because a time budget elapsed. Use a declared
completion event or explicit cancellation. An expiry or resource stop
follows its own authority and does not establish success or rollback.

## Formal Claim

```lean
import FormalSpecBackend

namespace FormalSpec

def permits_without_elapsed_timeout (mechanism : OperationMechanism) : Prop :=
  mechanism ≠ .elapsed_operation_deadline

end FormalSpec
```
