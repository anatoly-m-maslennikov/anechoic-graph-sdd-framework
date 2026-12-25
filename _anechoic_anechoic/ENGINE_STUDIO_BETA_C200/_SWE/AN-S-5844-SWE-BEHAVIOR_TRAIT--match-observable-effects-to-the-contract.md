---
atom_family: SPEC
atom_id: AN-S-5844
container:
  component: C200
tier: 2
context:
  template: behavior_trait
  viewpoint: SWE
state:
  status: active
  version: 2
  updated_at: '2026-12-25T00:23:58Z'
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-5844@1
---

## Summary

Match observable effects to the Contract

## Claim

Compare each consequential source effect with the exact Endpoint Contract
or Boundary. Compare the operation and its operands. Report an undeclared
operation or an unresolved operand as unverified. An existing-database open
matches its Contract only if it uses a native no-create operation on the
named database. This is a Static conformance rule: it does not decide who
can invoke an endpoint or which data they can access.

## Formal Claim

```lean
import Lean

namespace FormalSpec.DeclaredBehavior

open Lean

structure Effect where
  api : String
  operation : String
  operands : List (Option String)
  deriving FromJson

structure DeclaredEffect where
  api : String
  operation : String
  operands : List String
  deriving FromJson

structure Binding where
  revision : String
  declaredEffects : List DeclaredEffect
  deriving FromJson

structure Check where
  effect : Effect
  binding : Option Binding
  deriving FromJson

def verdict (check : Check) : String :=
  match check.effect.operands.mapM id, check.binding with
  | none, _ => "unresolved_operands"
  | some _, none => "unbound"
  | some operands, some binding =>
    if binding.declaredEffects.any (fun declared =>
      declared.api == check.effect.api &&
      declared.operation == check.effect.operation && declared.operands == operands)
    then "allowed"
    else "undeclared"

end FormalSpec.DeclaredBehavior
```
