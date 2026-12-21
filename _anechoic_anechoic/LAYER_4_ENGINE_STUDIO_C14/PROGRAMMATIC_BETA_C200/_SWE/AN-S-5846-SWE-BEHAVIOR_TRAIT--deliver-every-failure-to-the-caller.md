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
  status: active
  version: 1
  updated_at: '2026-12-19T11:44:07Z'
---

## Summary

Deliver every failure to the caller

## Claim

Return one failure report with every error, warning, and confirmed effect.
Forward the admitted owner reply intact. Preserve a confirmed abort, busy
refusal, missing target, or replaced identity as a known failure; do not
relabel it as unknown. After possible dispatch, missing or inadmissible
settlement evidence yields an unknown outcome for an unsettled effect.

## Formal Claim

```lean
import Policies.end_failed_invocations_without_retry_or_fallback

namespace FormalSpec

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

inductive ForwardObservation (Carrier : Type) where
  | not_dispatched
  | terminal_unavailable
  | received (receipt : Carrier)

def ForwardObservation.deliver (observed : ForwardObservation Carrier)
    (accept : Carrier → Option Output) (not_dispatched unavailable : Output) : Output :=
  match observed with
  | .not_dispatched => not_dispatched
  | .terminal_unavailable => unavailable
  | .received receipt => (accept receipt).getD unavailable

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
