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

A forwarding Contract that adopts settlement preservation must keep a
known failure distinct from an unknown outcome. A completed failure
reply can still describe an operation whose outcome is unknown.

## Formal Trait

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

-- Every reported error is returned, with earlier warnings preserved.
theorem Graph.error_is_returned
    (perform : {output : Type} → Endpoint output → Observation output Error Warning Effect)
    (endpoint : Endpoint Value) (next : Value → Graph Endpoint Effect)
    (warnings local_warnings : List Warning) (errors : Errors Error)
    (prior_effects local_effects : List Effect)
    (observed : perform endpoint = ⟨.error errors, local_warnings, local_effects⟩) :
    (.call endpoint next : Graph Endpoint Effect).run perform warnings prior_effects =
      ⟨⟨errors.to_list, warnings ++ local_warnings⟩, prior_effects ++ local_effects⟩ := by
  simp [Graph.run, Graph.run_observed, observed]

namespace Api

inductive Settlement where
  | succeeded
  | failed
  | unknown
  deriving DecidableEq

def Reply.settlement {Error Warning : Type} (is_unknown : Error → Bool)
    (reply : Reply Error Warning) : Settlement :=
  match reply.result with
  | .success => .succeeded
  | .fail errors => if errors.to_list.any is_unknown then .unknown else .failed

def Reply.preserves_settlement {Error Warning : Type} (is_unknown : Error → Bool)
    (reply : Reply Error Warning) (observed : Settlement) : Bool :=
  reply.settlement is_unknown == observed

theorem Reply.preserves_settlement_iff {Error Warning : Type} (is_unknown : Error → Bool)
    (reply : Reply Error Warning) (observed : Settlement) :
    reply.preserves_settlement is_unknown observed = true ↔ reply.settlement is_unknown = observed := by
  simp [Reply.preserves_settlement]

def Trait.preserve_settlement {Error Warning : Type} (is_unknown : Error → Bool) :
    Trait (Reply Error Warning) where
  name := "preserve_settlement"
  guarantee := {
    trait := fun _ => ULift.{1} (PLift (∀ (reply : Reply Error Warning) (observed : Settlement),
      reply.preserves_settlement is_unknown observed = true ↔ reply.settlement is_unknown = observed))
    evidence := ⟨⟨Reply.preserves_settlement_iff is_unknown⟩⟩ }

end Api

end FormalSpec
```
