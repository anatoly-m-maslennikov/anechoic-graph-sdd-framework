---
Atom Family: SPEC
Atom ID: AN-S-5847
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

Classify invalid input and internal errors

## Claim

Report invalid caller input as invalid_input and operational failure as
internal_error with a trace. Reject an empty write batch as invalid input
before dispatch. A missing or replaced expected database target, native
no-create admission failure, or confirmed native abort or busy refusal is a
typed operational outcome, not a fabricated success. Where health evaluates
an inventory, report an inventory health issue separately from a typed server
health failure. Use HTTP 400 and 500 at HTTP boundaries without prescribing a
new health transport schema.

## Formal Claim

```lean
import FormalSpecBackend

namespace FormalSpec

inductive ErrorClass where
  | invalid_input
  | internal_error
  deriving DecidableEq

def ErrorClass.http : ErrorClass → Nat × String
  | .invalid_input => (400, "invalid_input")
  | .internal_error => (500, "internal_error")

structure ErrorPolicy (Error : Type) where
  invalid_input : Error → Prop
  classify : Error → ErrorClass
  invalid_http : ∀ error, invalid_input error → (classify error).http = (400, "invalid_input")
  internal_http : ∀ error, ¬ invalid_input error → (classify error).http = (500, "internal_error")

inductive CallError (Cause : Type) where
  | invalid_input (diagnostic : String)
  | internal_error (cause : Cause) (trace : String)

def CallError.classify : CallError Cause → ErrorClass
  | .invalid_input _ => .invalid_input
  | .internal_error _ _ => .internal_error

theorem CallError.invalid_input_http (diagnostic : String) :
    (CallError.invalid_input (Cause := Cause) diagnostic).classify.http =
      (400, "invalid_input") := rfl

theorem CallError.internal_error_http (cause : Cause) (trace : String) :
    (CallError.internal_error cause trace).classify.http = (500, "internal_error") := rfl

def CallError.policy : ErrorPolicy (CallError Cause) where
  invalid_input := fun error => ∃ diagnostic, error = .invalid_input diagnostic
  classify := CallError.classify
  invalid_http := by
    intro error invalid
    rcases invalid with ⟨diagnostic, rfl⟩
    exact CallError.invalid_input_http diagnostic
  internal_http := by
    intro error internal
    cases error with
    | invalid_input diagnostic => exact False.elim (internal ⟨diagnostic, rfl⟩)
    | internal_error cause trace => exact CallError.internal_error_http cause trace

structure ContractGuarantees (contract : ExecutionContract Effect) (Error Warning : Type) where
  output_is_report : contract.output = Report Error Warning
  errors : ErrorPolicy Error

end FormalSpec
```
