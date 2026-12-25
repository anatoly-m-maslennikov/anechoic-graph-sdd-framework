---
atom_family: SPEC
atom_id: AN-S-5841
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

Preserve native database transaction abort

## Claim

Use the database's own transaction abort when a transaction fails. Do not
compensate for a failed invocation with application undo. A confirmed native
abort, or a pre-dispatch busy refusal, is a known failure with no commit
receipt; it is not an uncertain settlement. Only a dispatched transaction
whose settlement cannot be observed remains uncertain. Report confirmed
partial effects and distinguish that unknown outcome from a known refusal.

## Formal Claim

```lean
import FormalSpecBackend

namespace FormalSpec

def permits_without_application_rollback (mechanism : OperationMechanism) : Prop :=
  mechanism ≠ .application_compensation

end FormalSpec
```
