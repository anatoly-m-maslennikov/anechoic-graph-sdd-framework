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
