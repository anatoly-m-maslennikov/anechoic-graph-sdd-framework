---
atom_family: SPEC
atom_id: AN-S-5860
container:
  component: C200
tier: 2
context:
  template: behavior_trait
  viewpoint: SWE
state:
  status: draft
  version: 2
  updated_at: '2026-12-24T08:58:42Z'
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-5860@1
---

## Summary

Use Declared Model

## Claim

Resolve Model-owned rules from the admitted Model or an artifact bound to it.
A missing required declaration returns a typed error. Verify that changing
or removing the declaration affects behavior with implementation held fixed.

For a Model-governed effect, bind the preflight to the admitted Project,
Model and validator basis, exact source and proposed destination, applicable
population, and complete proposed effect set. The owning contract fixes the
subject and derives the required checks independently from the Model. Where
instance, formal, transition or population checks apply, none may be omitted
or chosen by the caller. Observe every required check on that exact subject
before dispatching once. A missing rule, unavailable validator, or rejected
check ends preflight with its typed error and no dispatch. Recheck the
subject at the owner boundary; a success against another subject is not
admission. This trait does not establish effect settlement, which requires
matching effect evidence under the settlement traits.

## Formal Claim

```lean
import FormalSpecBackend

namespace FormalSpec

def uses_declared_model {Model Key Value : Type}
    (declared effective : Model → Key → Option Value) : Prop :=
  ∀ model key, effective model key = declared model key

inductive ModelPreflightEvent (Subject Rule Failure : Type) where
  | checked (subject : Subject) (rule : Rule)
  | refused (subject : Subject) (failure : Failure)
  | rechecked (subject : Subject)
  | dispatched (subject : Subject)
  deriving DecidableEq

def required_model_preflight {Subject Rule Failure : Type}
    (check : Subject → Rule → Except Failure Unit) (recheck : Subject → Except Failure Unit)
    (subject : Subject) : List Rule → List (ModelPreflightEvent Subject Rule Failure)
  | [] => match recheck subject with
    | .error failure => [.refused subject failure]
    | .ok () => [.rechecked subject, .dispatched subject]
  | rule :: remaining => match check subject rule with
    | .error failure => [.refused subject failure]
    | .ok () => .checked subject rule :: required_model_preflight check recheck subject remaining

def checks_declared_model_before_dispatch {Subject Rule Failure : Type}
    (resolve : Subject → Except Failure (List Rule)) (check : Subject → Rule → Except Failure Unit)
    (recheck : Subject → Except Failure Unit) (subject : Subject)
    (observed : List (ModelPreflightEvent Subject Rule Failure)) : Prop :=
  observed = match resolve subject with
    | .error failure => [.refused subject failure]
    | .ok rules => required_model_preflight check recheck subject rules

end FormalSpec
```
