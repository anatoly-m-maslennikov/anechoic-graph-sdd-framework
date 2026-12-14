---
atom_family: SPEC
atom_id: AN-S-5846
container:
  component: C200
tier: 2
context:
  template: behavior_trait
  viewpoint: SWE
state:
  status: draft
  version: 1
  updated_at: '2026-12-13T16:08:08.872711+00:00'
---

## Summary

Deliver every failure to the caller

## Purpose

Return one failure report per failed invocation. Preserve every reported
error, warning, and confirmed effect. A lost acknowledgement leaves the
effect unknown unless independent evidence resolves it.

## Formal Trait

```lean
import FormalSpecBackend

namespace FormalSpec

def Graph.run (perform : {output : Type} → Endpoint output → Observation output Error Warning Effect)
    (graph : Graph Endpoint Effect) (warnings : List Warning := [])
    (prior_effects : List Effect := []) :
    Execution Error Warning Effect :=
  match graph with
  | .finish effects => ⟨⟨[], warnings⟩, prior_effects ++ effects⟩
  | .call endpoint next =>
    let observed := perform endpoint
    let warnings := warnings ++ observed.warnings
    let effects := prior_effects ++ observed.confirmed_effects
    match observed.result with
    | .ok output => (next output).run perform warnings effects
    | .error errors => ⟨⟨errors.to_list, warnings⟩, effects⟩

-- Every reported error is returned, with earlier warnings preserved.
theorem Graph.error_is_returned
    (perform : {output : Type} → Endpoint output → Observation output Error Warning Effect)
    (endpoint : Endpoint Value) (next : Value → Graph Endpoint Effect)
    (warnings local_warnings : List Warning) (errors : Errors Error)
    (prior_effects local_effects : List Effect)
    (observed : perform endpoint = ⟨.error errors, local_warnings, local_effects⟩) :
    (.call endpoint next : Graph Endpoint Effect).run perform warnings prior_effects =
      ⟨⟨errors.to_list, warnings ++ local_warnings⟩, prior_effects ++ local_effects⟩ := by
  simp [Graph.run, observed]

end FormalSpec
```
