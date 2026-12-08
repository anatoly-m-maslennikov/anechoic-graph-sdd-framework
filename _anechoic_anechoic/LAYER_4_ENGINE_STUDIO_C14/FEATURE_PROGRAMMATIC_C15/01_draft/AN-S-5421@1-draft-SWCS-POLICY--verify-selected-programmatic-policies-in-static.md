---
atom_family: SPEC
atom_id: AN-S-5421
container:
  component: C15
tier: 0
context:
  template: POLICY
  lens: SWD/SWCS
state:
  status: draft
  version: 1
  updated_at: '2026-12-08T16:29:25.729806+00:00'
concern:
  subject: Module
  relation: is_contained_by
  path: Model/Graph/Node//Artifact//SSOT//Realization/Content Artifacts
---

## Summary

Verify selected Programmatic Policies in Static

## Semantics

Apply this Policy when a selected Programmatic Policy requires a Static
check. Use the existing Static suite in C96. Spec Bind identifies the
implementing checker. The Policy and its selected scope define what to
check.

## Claim

### Prose Claim

Read the selected Policy revision, declared scope and values, and
effective checker settings. An enabled rule must run its bound checker
with the declared values and scope. Missing bindings, stale pins, and
settings that skip an enabled requirement leave that check incomplete.
Honor the declared selection of optional checks.

Use resolved source or Model facts to report violations. An unknown call,
rebound target, or heuristic candidate stays unverified until resolved.
Record the rule, analyzed source, and reason. A candidate alone does not
fail Static. An unresolved obligation required by the selected Policy
blocks a verified pass.

Retain the current policy limits and ownership. Apply AN-S-5050 to
module size, AN-S-5212 to configurable Python timeouts, and AN-S-5071
and AN-S-5072 to shared diagnostic and failure boundaries. For each
enabled checked rule, exercise a valid case and a violating case.

### Static case rules

- **Effective settings.** Select the active metric, threshold, scope,
  and severity. Exercise inputs at the declared limit and just above it.
- **Resolved findings.** A red finding needs a resolved source fact.
  Preserve a review finding for an unresolved candidate when required.
- **Configured timeouts.** Compare registered timeout use with the
  configured policy and scope. Exercise an applicable disabled setting.
- **Entry-point diagnostics.** Bind each registered operation to its
  declared shared failure boundary. In QA, count one diagnostic for the
  failed invocation. Assert the declared response or exit separately.
- **Registered signatures.** Compare known call arguments with the
  bound callback's accepted arguments. Use a functional control for
  unresolved dispatch.

### Optional diagnostics

An optional diagnostic may discard a malformed input when its result
only enriches the original failure. The original failure must still
reach the caller. Match the data use and error delivery. Keep the
finding in review when the caller's outcome is unverified. A cleanup
exception that replaces the original failure remains a violation.

### Reviewed failure patterns

- A returned error envelope, explicit refusal, or nonzero CLI exit
  establishes local failure evidence. Check the selected caller or
  interface before asserting delivery. A guard for absence alone is
  evidence for review.
- Empty-directory removal may return zero for exact ENOTEMPTY.
  Exclusive directory creation may accept FileExistsError when the
  next step safely opens the same directory. Other errors still surface.
- A timeout may trigger terminate or kill and another wait on the same
  proven subprocess. Report a relaunch as replay. Leave termination
  unverified when the child may still be running.
- Preserve rejected diagnostic input or the independent primary error.
  A resolved parse-only alternative remains in review until the owning
  claim admits its grammar and caller behavior.
- Detect repeated operation calls even when a result is assigned before
  return. Report silently skipped compilation and interrupted operations
  whose effect state is missing.

Pattern matches use resolved operations, operands, and outcome evidence.
A path or line number cannot grant an exception.

### Formal Claim

```lean
namespace ProgrammaticStaticPolicy

inductive Finding where
  | satisfied
  | violation
  | unverified

def result (bindingMatches ranConfiguredRule : Bool) (finding : Finding) :
    Finding :=
  if bindingMatches && ranConfiguredRule then finding else .unverified

def failsOnViolation : Finding → Bool
  | .violation => true
  | _ => false

def verifiedPass : Finding → Bool
  | .satisfied => true
  | _ => false

example : verifiedPass (result true true .satisfied) = true := by rfl
example : verifiedPass (result true false .satisfied) = false := by rfl
example : verifiedPass (result false true .satisfied) = false := by rfl
example : failsOnViolation (result true true .violation) = true := by rfl
example : failsOnViolation (result true true .unverified) = false := by rfl
example : verifiedPass (result true true .unverified) = false := by rfl

def diagnosticConforms (records : Nat) (declaredOutcomeObserved : Bool) : Bool :=
  records == 1 && declaredOutcomeObserved

example : diagnosticConforms 1 true = true := by rfl
example : diagnosticConforms 0 true = false := by rfl
example : diagnosticConforms 2 true = false := by rfl
example : diagnosticConforms 1 false = false := by rfl

def optionalNoteAllowed (onlyEnrichesFailure originalFailureDelivered : Bool) :=
  onlyEnrichesFailure && originalFailureDelivered

example : optionalNoteAllowed true true = true := by rfl
example : optionalNoteAllowed true false = false := by rfl
example : optionalNoteAllowed false true = false := by rfl

def expectedFilesystemOutcome
    (exactCondition sameOperation outcomeVerified : Bool) : Bool :=
  exactCondition && sameOperation && outcomeVerified

def shutdownIsReaping (sameChild signalThenWait noLaunch : Bool) : Bool :=
  sameChild && signalThenWait && noLaunch

example : expectedFilesystemOutcome true true true = true := by rfl
example : expectedFilesystemOutcome false true true = false := by rfl
example : expectedFilesystemOutcome true false true = false := by rfl
example : expectedFilesystemOutcome true true false = false := by rfl
example : shutdownIsReaping true true true = true := by rfl
example : shutdownIsReaping true true false = false := by rfl
example : shutdownIsReaping false true true = false := by rfl

end ProgrammaticStaticPolicy
```
