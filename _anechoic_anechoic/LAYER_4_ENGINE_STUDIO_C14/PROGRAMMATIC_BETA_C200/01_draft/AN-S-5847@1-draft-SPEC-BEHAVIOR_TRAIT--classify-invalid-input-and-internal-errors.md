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

-- An adopter can require a typed report with this error mapping.
structure ContractGuarantees (contract : ApiContract Effect) (Error Warning : Type) where
  output_is_report : contract.output = Report Error Warning
  errors : ErrorPolicy Error

end FormalSpec
```
