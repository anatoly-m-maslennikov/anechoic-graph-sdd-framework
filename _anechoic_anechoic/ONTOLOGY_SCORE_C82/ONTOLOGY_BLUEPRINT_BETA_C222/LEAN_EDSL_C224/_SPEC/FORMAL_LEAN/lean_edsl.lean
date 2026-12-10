import Lean

namespace Anechoic.RelationModel

structure Cardinality where
  minimum : Nat
  maximum : Option Nat
  deriving DecidableEq, Repr

end Anechoic.RelationModel

namespace Anechoic.Model

open Anechoic.RelationModel

inductive ValidationScope where
  | model | real

abbrev ValidationScope.Result : ValidationScope → Type
  | .model => Option String
  | .real => Prop

structure Validation (scope : ValidationScope) (Subject : Type u) where
  check : Subject → scope.Result

def Validation.require (condition : Bool) (issue : String) : ValidationScope.Result .model :=
  if condition then none else some issue

theorem require_accepts_true (issue : String) :
    Validation.require true issue = none := rfl

theorem require_reports_false (issue : String) :
    Validation.require false issue = some issue := rfl

def check_manifest_value {Subject : Type u} (validation : Validation .model Subject)
    (value : Subject) (origin : String) : IO Unit := do
  if let some issue := validation.check value then
    throw (IO.userError s!"{origin}: {issue}")

inductive ValueRule (Format : Type) where
  | open_list
  | closed_list (values : List Format)
  | predicate (accepts : Format → Prop) (decision : DecidablePred accepts)
      (witness : Option Format := none)

structure ValueDeclaration where
  cardinality : Cardinality
  format : Type := Empty
  rule : Option (ValueRule format) := none
  authority : Option String := none

def ValueDeclaration.allows (declaration : ValueDeclaration) (value : declaration.format)
    (open_values : List declaration.format := []) : Prop :=
  match declaration.rule with
  | none => True
  | some .open_list => value ∈ open_values
  | some (.closed_list values) => value ∈ values
  | some (.predicate accepts _ _) => accepts value

def cardinality_allows (cardinality : Cardinality) (count : Nat) : Bool :=
  decide (cardinality.minimum ≤ count) &&
    cardinality.maximum.all (fun maximum => decide (count ≤ maximum))

def cardinality_validation (bounds : Cardinality) : Validation .real Nat where
  check := fun count => cardinality_allows bounds count = true

end Anechoic.Model
