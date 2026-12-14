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
  status: draft
  version: 1
  updated_at: '2026-12-13T16:08:07.322917+00:00'
---

## Summary

Preserve native database transaction abort

## Purpose

Use the database's own transaction abort when a transaction fails. Do not
compensate for a failed invocation with application undo. Report confirmed
partial effects and distinguish an unknown commit outcome from a known
refusal.

## Formal Trait

```lean
import FormalSpecBackend

namespace FormalSpec

def permits_without_application_rollback (mechanism : OperationMechanism) : Prop :=
  mechanism ≠ .application_compensation

end FormalSpec
```
