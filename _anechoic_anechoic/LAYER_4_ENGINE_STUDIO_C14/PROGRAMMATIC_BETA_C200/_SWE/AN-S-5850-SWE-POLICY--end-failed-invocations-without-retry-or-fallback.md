---
Atom Family: SPEC
Atom ID: AN-S-5850
Context:
  Template: policy
  Specification:
    Tier: 2
    Viewpoint: SWE
Relations:
  IS_CONTAINED_BY: C200
State:
  Status: active
  Version: 1
---

## Summary

End failed invocations without retry or fallback

## Claim

On a reported failure or unknown outcome, terminate the invocation and
report it. A later attempt requires a separately initiated request.
Retaining the already-served Model leaves the failed invocation failed.

## Formal Claim

```lean
import FormalSpecBackend

namespace FormalSpec

def Graph.run_observed (perform : {output : Type} → Endpoint output → Observation output Error Warning Effect)
    (observe : {output : Type} → Evidence → Endpoint output → output → Evidence)
    (graph : Graph Endpoint Effect) (evidence : Evidence) (warnings : List Warning := [])
    (prior_effects : List Effect := []) : Execution Error Warning Effect × Evidence :=
  match graph with
  | .finish effects => (⟨⟨[], warnings⟩, prior_effects ++ effects⟩, evidence)
  | .call endpoint next =>
    let observed := perform endpoint
    let warnings := warnings ++ observed.warnings
    let effects := prior_effects ++ observed.confirmed_effects
    match observed.result with
    | .ok output => (next output).run_observed perform observe (observe evidence endpoint output) warnings effects
    | .error errors => (⟨⟨errors.to_list, warnings⟩, effects⟩, evidence)

def Graph.run (perform : {output : Type} → Endpoint output → Observation output Error Warning Effect)
    (graph : Graph Endpoint Effect) (warnings : List Warning := [])
    (prior_effects : List Effect := []) : Execution Error Warning Effect :=
  (graph.run_observed perform (fun (_ : Unit) _ _ => ()) () warnings prior_effects).1

theorem Graph.failure_does_not_continue
    (perform : {output : Type} → Endpoint output → Observation output Error Warning Effect)
    (endpoint : Endpoint Value) (left right : Value → Graph Endpoint Effect)
    (errors : Errors Error) (warnings : List Warning) (effects : List Effect)
    (reported : (perform endpoint).result = .error errors) :
    (.call endpoint left : Graph Endpoint Effect).run perform warnings effects =
      (.call endpoint right : Graph Endpoint Effect).run perform warnings effects := by
  simp [Graph.run, Graph.run_observed, reported]

end FormalSpec
```
