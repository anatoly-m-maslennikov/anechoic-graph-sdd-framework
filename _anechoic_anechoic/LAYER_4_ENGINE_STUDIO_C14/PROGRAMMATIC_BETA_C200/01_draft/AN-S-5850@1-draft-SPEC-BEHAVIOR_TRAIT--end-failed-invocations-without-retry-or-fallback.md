---
atom_family: SPEC
atom_id: AN-S-5850
container:
  component: C200
tier: 2
context:
  template: behavior_trait
  viewpoint: SWE
state:
  status: draft
  version: 1
  updated_at: '2026-12-13T16:08:09.533762+00:00'
---

## Summary

End failed invocations without retry or fallback

## Purpose

On a reported failure or unknown outcome, terminate the invocation and
report it. A later attempt requires a separately initiated request.
Retaining the already-served Model leaves the failed invocation failed.

## Formal Trait

```lean
import BehaviorTraits.deliver_every_failure_to_the_caller

namespace FormalSpec

-- After a reported error, the result is independent of the continuation.
theorem Graph.failure_does_not_continue
    (perform : {output : Type} → Endpoint output → Observation output Error Warning Effect)
    (endpoint : Endpoint Value) (left right : Value → Graph Endpoint Effect)
    (errors : Errors Error) (warnings : List Warning) (effects : List Effect)
    (reported : (perform endpoint).result = .error errors) :
    (.call endpoint left : Graph Endpoint Effect).run perform warnings effects =
      (.call endpoint right : Graph Endpoint Effect).run perform warnings effects := by
  simp [Graph.run, Graph.run_observed, reported]

end FormalSpec
```
