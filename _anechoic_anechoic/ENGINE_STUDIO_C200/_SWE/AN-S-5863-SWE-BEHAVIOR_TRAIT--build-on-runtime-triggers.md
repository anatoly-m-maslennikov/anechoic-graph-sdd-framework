---
atom_family: SPEC
atom_id: AN-S-5863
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

Build on Runtime triggers

## Claim

Engine Runtime triggers a builder when its inputs change. The builder
processes the supplied input basis and publishes once if the build
succeeds. Keep previous-publication and current-state comparisons out of
the builder.

The builder can read and validate its declared inputs and confirm the
commit receipt for the triggered invocation.

## Formal Claim

```lean
import FormalSpecBackend

namespace FormalSpec

def permits_builder_mechanism (mechanism : OperationMechanism) : Prop :=
  mechanism ≠ .compare_previous_publication ∧ mechanism ≠ .compare_current_state

end FormalSpec
```
