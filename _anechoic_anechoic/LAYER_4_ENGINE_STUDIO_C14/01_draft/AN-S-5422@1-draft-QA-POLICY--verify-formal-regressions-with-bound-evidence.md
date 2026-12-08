---
atom_family: SPEC
atom_id: AN-S-5422
container:
  component: C14
tier: 1
context:
  template: POLICY
  lens: QA
state:
  status: draft
  version: 1
  updated_at: '2026-12-08T14:30:12.462802+00:00'
---

## Summary

Verify formal regressions with bound evidence

## Semantics

Apply this Policy when a registered regression claims conformance to a
formal rule. Use the existing Static, Functional, and packaged E2E or
canary suites. This Policy defines the required evidence for that case.

## Claim

### Prose Claim

Identify the exact governing claim, checked implementation or build,
selected Project and route where applicable, test ID, input, and
observed outcome. Record any missing execution, unsupported operation,
or failed observation as incomplete.

Generate inputs and assertions from the admitted Model, Contract,
Solution, or Policy when its predicates are executable. Reuse C92's
bounded case generation. Use a fixture for properties that require
a real resource, timing, fault, restart, or packaged interface.
Use an expected result defined by the governing claim. For parity
checks, verify each result against that expectation.

For a registered regression, keep a valid control and a negative
control that reproduces the defect or omits the required effect.
Qualification receipts identify the exact image, Project, port,
and probe where applicable. A wrong target or a skipped required
check prevents a verified pass.

### Formal Claim

```lean
namespace FormalVerificationPolicy

structure Evidence where
  claimMatches : Bool
  subjectMatches : Bool
  caseExecuted : Bool
  expectedOutcomeObserved : Bool
  validControlPassed : Bool
  defectControlRejected : Bool

def verified (e : Evidence) : Bool :=
  e.claimMatches && e.subjectMatches && e.caseExecuted &&
  e.expectedOutcomeObserved && e.validControlPassed && e.defectControlRejected

def valid : Evidence := ⟨true, true, true, true, true, true⟩

example : verified valid = true := by rfl
example : verified { valid with claimMatches := false } = false := by rfl
example : verified { valid with subjectMatches := false } = false := by rfl
example : verified { valid with caseExecuted := false } = false := by rfl
example : verified { valid with expectedOutcomeObserved := false } = false := by rfl
example : verified { valid with validControlPassed := false } = false := by rfl
example : verified { valid with defectControlRejected := false } = false := by rfl

end FormalVerificationPolicy
```
