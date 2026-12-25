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
  status: archived
  version: 1
  updated_at: '2026-12-19T11:44:07Z'
---

## Summary

Keep observable behavior within its authority

## Claim

Bind each consequential source effect to the exact Endpoint and reviewed
Contract or Boundary. Compare the operation and its operands. An unbound
call or unresolved operand remains unverified. For an existing database open,
the authority must name native no-create admission and the expected file
identity; a path check surrounding a create-capable open does not authorize
it. The private C202 RW endpoint trusts its authenticated local administrator
and authorizes native DuckDB SQL on the issued connection, not a list of
individual SQL objects. Where a higher-level operation has a narrower
Contract, check its effects against that Contract.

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

structure Permission where
  api : String
  operation : String
  operands : List String
  deriving FromJson

structure Binding where
  revision : String
  permissions : List Permission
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
    if binding.permissions.any (fun permission =>
      permission.api == check.effect.api &&
      permission.operation == check.effect.operation && permission.operands == operands)
    then "allowed"
    else "undeclared"

end FormalSpec.DeclaredBehavior
```
