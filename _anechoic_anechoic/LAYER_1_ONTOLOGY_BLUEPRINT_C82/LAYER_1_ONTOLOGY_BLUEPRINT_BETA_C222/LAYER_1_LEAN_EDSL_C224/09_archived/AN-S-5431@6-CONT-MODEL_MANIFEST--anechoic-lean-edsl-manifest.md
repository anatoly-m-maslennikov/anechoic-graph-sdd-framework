---
Atom Family: SPEC
Atom ID: AN-S-5431
Concern:
  Subject: Anechoic Lean eDSL
  Path: Model
  Relation: IS_CONTAINED_BY
Context:
  Template: model_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C224
  IS_REPLACEMENT_FOR:
  - AN-S-5431@5
  - AN-S-5431@4
  - AN-S-5431@3
  - AN-S-5431@1
  - AN-S-5431@2
State:
  Status: archived
  Version: 6
---

## Summary

Anechoic Lean eDSL Manifest

## Meaning

The Anechoic Lean eDSL supplies reusable Lean types and definitions for Model Manifests.
It belongs directly to the Anechoic Canonical Model.

## Formal Manifest

```lean
import Lean
import Std.Time.Format
namespace Anechoic.RelationModel

structure Cardinality where
  minimum : Nat
  maximum : Option Nat
  deriving DecidableEq, Repr

end Anechoic.RelationModel

namespace Anechoic.Model
open Anechoic.RelationModel

inductive ValueRule (Format : Type) where
  | open_list
  | closed_list (values : List Format)
  | predicate (accepts : Format → Prop) (decision : DecidablePred accepts)
      (witness : Option Format := none)

def positive_nat : ValueRule Nat :=
  .predicate (fun value => 0 < value) (fun _ => inferInstance)

def zoned_iso8601 : ValueRule String :=
  .predicate (fun value => (Std.Time.ZonedDateTime.fromISO8601String value).isOk = true)
    (fun _ => inferInstance)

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

inductive RootProperties where
  | open_list (mandatory : List String)
  | closed_list (mandatory : List String)
  deriving DecidableEq

def RootProperties.admits (rule : RootProperties) (names : List String) : Bool :=
  match rule with
  | .open_list required => required.all names.contains && decide names.Nodup
  | .closed_list required => names.isPerm required

def cardinality_allows (cardinality : Cardinality) (count : Nat) : Bool :=
  decide (cardinality.minimum ≤ count) &&
    cardinality.maximum.all (fun maximum => decide (count ≤ maximum))

end Anechoic.Model
```
