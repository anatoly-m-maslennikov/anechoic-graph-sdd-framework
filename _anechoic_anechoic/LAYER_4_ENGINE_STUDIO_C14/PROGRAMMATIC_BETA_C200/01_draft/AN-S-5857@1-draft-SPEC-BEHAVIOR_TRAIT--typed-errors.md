---
atom_family: SPEC
atom_id: AN-S-5857
container:
  component: C200
tier: 2
context:
  template: behavior_trait
  viewpoint: SWE
state:
  status: draft
  version: 1
  updated_at: '2026-12-15T14:01:54+00:00'
---

## Summary

Typed Errors

## Purpose

Declare each recognized failure as a named case with the evidence that
case requires. Preserve the case and its evidence through error wrapping.
Use the endpoint's existing classification and settlement rules.

## Formal Trait

```lean
import BehaviorTraits.classify_invalid_input_and_internal_errors

namespace FormalSpec

structure TypedErrors (Cause Error : Type) where
  encode : Cause → Error
  decode : Error → Option Cause
  preserves_cause : ∀ cause, decode (encode cause) = some cause

def typed_errors (mapping : TypedErrors Cause Error) : Guarantee Input where
  trait := fun _ => ULift.{1} (TypedErrors Cause Error)
  evidence := ⟨mapping⟩

def CallError.typed_cause : CallError Cause → Option (Cause × String)
  | .invalid_input _ => none
  | .internal_error cause trace => some (cause, trace)

theorem CallError.preserves_internal_cause (cause : Cause) (trace : String) :
    (CallError.internal_error cause trace).typed_cause = some (cause, trace) := rfl

def CallError.typed_errors : TypedErrors (Cause × String) (CallError Cause) where
  encode := fun (cause, trace) => .internal_error cause trace
  decode := CallError.typed_cause
  preserves_cause := fun (cause, trace) => CallError.preserves_internal_cause cause trace

def Api.Trait.typed_errors {Cause Warning : Type} : Api.Trait (Api.Reply (CallError Cause) Warning) where
  name := "typed_errors"
  guarantee := FormalSpec.typed_errors (CallError.typed_errors (Cause := Cause))

end FormalSpec
```
