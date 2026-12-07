# Anechoic Lean eDSL Manifest

## Meaning

The Anechoic Lean eDSL supplies reusable Lean types and definitions for Model Manifests.
It belongs directly to the Anechoic Model.

## Formal Manifest

```lean
def anechoic_lean_edsl_parent : ModelRelationFact :=
  ⟨"Model/Anechoic Lean eDSL", is_contained_by, anechoic_model.address⟩
```

```lean
namespace Anechoic.RelationModel

inductive Authority where
  | ssot | derived
  deriving DecidableEq, Repr

structure Cardinality where
  minimum : Nat
  maximum : Option Nat
  deriving DecidableEq, Repr

end Anechoic.RelationModel
```

```lean
structure ModelRelationFact where
  source : String
  relation : Relation
  target : String

inductive ValueRule (Format : Type) where
  | open_list
  | closed_list (values : List Format)
  | predicate (accepts : Format → Prop) (decision : DecidablePred accepts)

structure ValueDeclaration where
  cardinality : Cardinality
  format : Type := Empty
  rule : Option (ValueRule format) := none
  authority : Option Authority := none

def ValueDeclaration.allows (declaration : ValueDeclaration) (value : declaration.format)
    (open_values : List declaration.format := []) : Prop :=
  match declaration.rule with
  | none => True
  | some .open_list => value ∈ open_values
  | some (.closed_list values) => value ∈ values
  | some (.predicate accepts _) => accepts value
```

## Formal Validation

```lean
theorem anechoic_lean_edsl_parent_is_direct :
    (anechoic_lean_edsl_parent.relation.name, anechoic_lean_edsl_parent.target) =
    (is_contained_by.name, anechoic_model.address) := rfl
```
