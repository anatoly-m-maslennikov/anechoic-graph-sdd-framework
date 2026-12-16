---
atom_family: SPEC
atom_id: AN-S-5847
container:
  component: C200
tier: 2
context:
  template: behavior_trait
  viewpoint: SWE
state:
  status: draft
  version: 1
  updated_at: '2026-12-13T16:08:09.048156+00:00'
---

## Summary

Classify invalid input and internal errors

## Purpose

Report invalid caller input as invalid_input and a failure of the admitted
operation as internal_error. At a Beta HTTP boundary, map them to 400 and
500 respectively. Preserve a trace for internal failures under the
applicable logging and reply contract.

Report a malformed build request as invalid input. When the builder skips
an invalid Manifest under its Contract, report a warning for that
Manifest. Report an operational compiler, filesystem, or database
failure as an internal error and preserve the actual settlement.

The shared error type owns the two error classes. A Contract selects
the standard classification and supplies its domain-specific causes.

## Formal Trait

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

def classify_errors (cause : Type) : Guarantee Input where
  trait := fun _ => ULift.{1} (ErrorPolicy (CallError cause))
  evidence := ⟨CallError.policy⟩

-- An adopter can require a typed report with this error mapping.
structure ContractGuarantees (contract : ExecutionContract Effect) (Error Warning : Type) where
  output_is_report : contract.output = Report Error Warning
  errors : ErrorPolicy Error

def Api.Trait.classify_errors {Cause Warning : Type} : Api.Trait (Api.Reply (CallError Cause) Warning) where
  name := "classify_errors"
  guarantee := FormalSpec.classify_errors Cause

end FormalSpec
```
