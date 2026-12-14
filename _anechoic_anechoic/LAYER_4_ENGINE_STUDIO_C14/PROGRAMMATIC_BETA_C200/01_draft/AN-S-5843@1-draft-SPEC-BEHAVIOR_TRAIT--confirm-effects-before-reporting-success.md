---
atom_family: SPEC
atom_id: AN-S-5843
container:
  component: C200
tier: 2
context:
  template: behavior_trait
  viewpoint: SWE
state:
  status: draft
  version: 1
  updated_at: '2026-12-13T16:08:07.876393+00:00'
---

## Summary

Confirm effects before reporting success

## Purpose

Report success only after the declared work is confirmed. For a publication,
require a commit receipt for the exact invocation and candidate. Allow an
effect-free success only when the Contract explicitly admits that outcome.

## Formal Trait

```lean
import FormalSpecBackend

namespace FormalSpec

def Graph.has_effect_evidence (on_success : {output : Type} → Endpoint output → List Effect)
    (observed : List Effect) : Graph Endpoint Effect → Prop
  | .finish effects => ∀ effect ∈ effects, effect ∈ observed
  | .call endpoint next => ∀ output,
      (next output).has_effect_evidence on_success (observed ++ on_success endpoint)

end FormalSpec
```
