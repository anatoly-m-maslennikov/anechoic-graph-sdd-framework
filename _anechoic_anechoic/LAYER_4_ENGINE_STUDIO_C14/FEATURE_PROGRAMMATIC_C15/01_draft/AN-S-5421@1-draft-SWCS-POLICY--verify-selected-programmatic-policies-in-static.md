---
atom_family: SPEC
atom_id: AN-S-5421
container:
  component: C15
tier: 0
context:
  template: POLICY
  viewpoint: SWD/SWCS
state:
  status: draft
  version: 1
  updated_at: '2026-12-08T17:49:45.936027+00:00'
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

### Resolved path evidence

Project resolved AST paths with their ordered attempts, failures, and
undo operations. Check the returned outcome and effect certainty
against the Policy in Lean. Keep unresolved paths visible and preserve
a violation witnessed before the unresolved step.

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

structure PathEvidence where
  resolved : Bool
  failed : Bool
  returned : Bool
  processExit : Bool
  confirmedEffects : Bool
  unknownEffects : Bool
  reply : List String
  events : List (String × String × Bool)

inductive PathVerdict where
  | pass
  | violation
  | unverified
  deriving BEq

def pathEffects (events : List (String × String × Bool))
    (attempted failed : List String := []) : Bool :=
  match events with
  | [] => true
  | (_, _, false) :: rest => pathEffects rest attempted failed
  | ("attempt", target, true) :: rest =>
      !failed.contains target && pathEffects rest (target :: attempted) failed
  | ("failure", _, true) :: rest =>
      pathEffects rest attempted attempted
  | ("custom_undo", _, true) :: _ => false
  | _ :: rest => pathEffects rest attempted failed

def allowedReplies (confirmed unknown : Bool) : List String :=
  if unknown then
    if confirmed then ["report_unknown_with_confirmed_effects"]
    else ["report_unknown", "report_unknown_with_confirmed_effects"]
  else if confirmed then ["report_partial"]
  else ["report_error"]

def replyConforms (path : PathEvidence) : Bool :=
  let permitted := allowedReplies path.confirmedEffects path.unknownEffects
  path.returned && !path.reply.isEmpty && path.reply.all permitted.contains

def failurePath (path : PathEvidence) : PathVerdict :=
  if !pathEffects path.events then .violation
  else if !path.resolved then .unverified
  else if !path.failed then .pass
  else if path.processExit then
    if !path.returned || path.reply != ["nonzero_exit"] then .violation
    else if path.confirmedEffects || path.unknownEffects then .unverified
    else .pass
  else if replyConforms path then .pass
  else .violation

def failurePaths (bound : Bool) (paths : List PathEvidence) : PathVerdict :=
  let results := paths.map failurePath
  if results.contains .violation then .violation
  else if !bound || results.contains .unverified || paths.isEmpty then .unverified
  else .pass

example : pathEffects [("attempt", "A", true), ("failure", "", true),
  ("attempt", "A", true)] = false := by rfl
example : pathEffects [("attempt", "A", true), ("failure", "", true),
  ("native_abort", "", true)] = true := by rfl
example : pathEffects [("custom_undo", "", true)] = false := by rfl

end ProgrammaticStaticPolicy
```
