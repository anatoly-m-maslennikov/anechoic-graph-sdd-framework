---
atom_family: SPEC
atom_id: AN-S-5858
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

Reply Correlation

## Claim

Accept a reply only when the observed exchange identifies the exact
invocation. Reuse an invocation or attempt ID where the Contract
already has one. Check the owner, route, and payload evidence required by
the Contract before forwarding the original typed reply. Creation replies
also correlate the requested path and created file identity; open and query
replies correlate the same expected admitted identity.

## Formal Claim

```lean
import FormalSpecBackend

namespace FormalSpec.Api

structure ReplyObservation (Output : Type) where
  invocation_id : String
  output : Output

def ReplyObservation.matches (reply : ReplyObservation Output) (expected : String) : Bool :=
  expected != "" && reply.invocation_id == expected

theorem ReplyObservation.matches_iff (reply : ReplyObservation Output) (expected : String) :
    reply.matches expected = true ↔ expected ≠ "" ∧ reply.invocation_id = expected := by
  simp [ReplyObservation.matches]

def ReplyObservation.accept (reply : ReplyObservation Output) (expected : String)
    (admitted : Output → Bool) : Option Output :=
  if reply.matches expected && admitted reply.output then some reply.output else none

theorem ReplyObservation.accepts_exact_output (reply : ReplyObservation Output)
    (expected : String) (admitted : Output → Bool) (output : Output) :
    reply.accept expected admitted = some output ↔
      (reply.matches expected = true ∧ admitted reply.output = true) ∧ reply.output = output := by
  unfold ReplyObservation.accept
  split <;> simp_all

def Trait.reply_correlation : Trait Output where
  name := "reply_correlation"
  guarantee := {
    trait := fun ReplyBody => ULift.{1} (PLift (∀ reply : ReplyObservation ReplyBody, ∀ expected,
      reply.matches expected = true ↔ expected ≠ "" ∧ reply.invocation_id = expected))
    evidence := ⟨⟨ReplyObservation.matches_iff⟩⟩ }

end FormalSpec.Api
```
