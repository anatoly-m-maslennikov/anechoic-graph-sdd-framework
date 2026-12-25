---
Atom Family: SPEC
Atom ID: AN-S-5653
Context:
  Template: model_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C235
  IS_REPLACEMENT_FOR:
  - AN-S-5653@4
  - AN-S-5653@3
  - AN-S-5653@1
  - AN-S-5653@2
State:
  Status: archived
  Version: 5
---

## Summary

Lifecycle Manifest base types

## Meaning

A lifecycle declares its initial Status, permitted transitions, and the effect of each transition.
The Model validator checks the declaration before use.

## Formal Manifest

```lean
import LAYER_2_ANECHOIC_ABSTRACT_MODEL_C225.validation_manifest_validation_manifest
namespace Anechoic.Model

inductive LifecycleEffect where
  | change_status | promote
  deriving DecidableEq, Repr

structure LifecycleTransition where
  from_status : String
  to_status : String
  effect : LifecycleEffect
  validate_revision : Bool := false
  deriving DecidableEq, Repr

structure LifecycleManifest where
  subject : String
  statuses : List String
  initial_status : String
  transitions : List LifecycleTransition
  default_promotion_status : Option String := none

def lifecycle_manifest_validation : Validation .model LifecycleManifest where
  check := fun lifecycle =>
    Validation.require (!lifecycle.subject.trimAscii.isEmpty) "Lifecycle subject must not be blank" <|>
    Validation.require (decide lifecycle.statuses.Nodup && lifecycle.statuses.all (fun status =>
      !status.trimAscii.isEmpty)) "Lifecycle Status names must be distinct and nonblank" <|>
    Validation.require (lifecycle.statuses.contains lifecycle.initial_status)
      "The initial Status must belong to the lifecycle" <|>
    Validation.require (lifecycle.transitions.all (fun edge =>
      edge.from_status != edge.to_status && lifecycle.statuses.contains edge.from_status &&
      lifecycle.statuses.contains edge.to_status)) "Transitions must use distinct declared Statuses" <|>
    Validation.require (decide (lifecycle.transitions.map (fun edge =>
      (edge.from_status, edge.to_status))).Nodup) "A Status transition can be declared only once" <|>
    Validation.require (lifecycle.default_promotion_status.all (fun target =>
      lifecycle.transitions.any (fun edge =>
        edge.from_status == lifecycle.initial_status && edge.to_status == target && edge.effect == .promote)))
      "The default promotion must leave the initial Status along a declared promotion"

end Anechoic.Model
```
