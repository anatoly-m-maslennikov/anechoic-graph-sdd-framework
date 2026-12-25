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
  status: active
  version: 1
  updated_at: '2026-12-19T11:44:07Z'
---

## Summary

Confirm effects before reporting success

## Claim

Report success only after the declared work is confirmed. For a publication,
require a commit receipt for the exact invocation and candidate. For database
creation, require the matching path and created file identity; for an existing
open or query, require the admitted identity still match. An effect-free
success is allowed only when the Contract explicitly admits that outcome.

## Formal Claim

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
