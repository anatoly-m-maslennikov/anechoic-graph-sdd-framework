---
atom_family: SPEC
atom_id: AN-S-5422
container:
  component: C14
tier: 1
context:
  template: POLICY
  viewpoint: QA
state:
  status: draft
  version: 1
  updated_at: '2026-12-08T17:49:45.936027+00:00'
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

### Audit coverage rules

Register a case for each confirmed Problem, including a Resolved
Problem. Link its governing rule, check, and expected observation.
Keep an explicit dependency when the Model, Contract, or Solution
lacks authority. Record proposed, executed, and unverified coverage
separately. A Problem's disposition does not determine its coverage.

- **Exact authority.** Read the selected revision, Project Model,
  entry point, and expected behavior from their governing sources.
- **Suite execution.** Verify the effective selector and runner.
  Check prerequisites before executing the selected suite.
- **Generated controls.** Use the current rule for the generated
  input and independent expected result. Preserve historical cases.
- **Behavior and effects.** Assert outcomes, permitted effects,
  cardinality, order, and preserved state through a bound interface.
- **Operational profile.** Exercise the admitted workload,
  contention, platform, and configured limits. Measure unknown
  latency and capacity before using them as pass criteria.
- **Candidate qualification.** Bind the real probe, target Project,
  image, and release profile. Retain failure evidence after cleanup.
- **Receipt checks.** Verify each observation and its identity.
  Compare only equivalent experiments and require recorded execution.
- **Approved scope.** Compare declared operations and actual changes
  with the recorded authorization. Ask the Operator to resolve an
  ambiguous change before claiming compliance.

### Failure-pattern controls

- Observe the caller's error body or exit and count its diagnostic
  independently. A successful response or an unread error object must
  fail the delivery control.
- Exercise genuine occupied and nonempty directories, then inject a
  different I/O failure. Check the declared state and removal count.
- Exercise shutdown of the same child, a replay, and unconfirmed
  termination. Observe requested attempts and child settlement separately.
- Reject malformed input, preserve required diagnostics, and exercise
  each admitted parser and a rejected grammar. Keep unknown delivery
  and unknown grammars unverified.
- Inject repeated calls, silent compilation skips, and interruption.
  Assert the attempt count and effect certainty independently of the
  return value. Keep the prior confirmed findings as negative controls.

### Equivalent implementations

Apply the same failure expectations to equivalent source shapes.
Generate caller-facing reply controls from the Lean Policy and assert
the diagnostic count and external effects independently. Keep a
counterexample that reports the wrong effect certainty.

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

inductive Coverage where
  | authorityPending
  | checkPending
  | verified

def coverage (governingClaim boundCase : Bool) (evidence : Evidence) : Coverage :=
  if !governingClaim then .authorityPending
  else if boundCase && verified evidence then .verified
  else .checkPending

example : coverage false true valid = .authorityPending := by rfl
example : coverage true false valid = .checkPending := by rfl
example : coverage true true { valid with caseExecuted := false } = .checkPending := by rfl
example : coverage true true valid = .verified := by rfl

def failureObservation
    (e : Evidence) (diagnosticCount : Nat)
    (attemptsMatch effectsMatch : Bool) : Bool :=
  verified e && diagnosticCount == 1 && attemptsMatch && effectsMatch

example : failureObservation valid 1 true true = true := by rfl
example : failureObservation valid 0 true true = false := by rfl
example : failureObservation valid 2 true true = false := by rfl
example : failureObservation valid 1 false true = false := by rfl
example : failureObservation valid 1 true false = false := by rfl

end FormalVerificationPolicy
```
