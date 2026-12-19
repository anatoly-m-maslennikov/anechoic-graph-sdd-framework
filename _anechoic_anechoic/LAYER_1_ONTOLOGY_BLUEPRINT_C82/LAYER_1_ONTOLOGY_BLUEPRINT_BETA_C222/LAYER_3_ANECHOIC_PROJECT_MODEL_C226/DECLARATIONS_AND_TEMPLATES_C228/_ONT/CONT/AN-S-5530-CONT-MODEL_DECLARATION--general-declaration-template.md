---
Atom Family: SPEC
Atom ID: AN-S-5530
Context:
  Template: model_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C228
  IS_REPLACEMENT_FOR:
  - AN-S-5530@4
  - AN-S-5530@1
  - AN-S-5530@2
  - AN-S-5530@3
State:
  Status: active
  Version: 5
---

## Summary

General Declaration Template

## Meaning

A Declaration declares a named entry, its direct parent, and the Relation to that parent.
The Model tree uses these declarations. Concern provides navigation.
Model containment and parentage can connect any declared Model entries. The child selects its direct parent and Relation.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_declaration_relation_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

structure DeclarationAxes where
  authority : String
  ontology_level : String

structure Declaration where
  name : String
  parent : String
  parent_relation : Relation
  axes : DeclarationAxes

def model_parentage_separator : String := " is_parent_of "

def Declaration.parent_fact (declaration : Declaration) : ModelRelationFact :=
  let separator := match declaration.parent_relation.name with
    | "IS_CONTAINED_BY" => "/"
    | "IS_CHILD_OF" => model_parentage_separator
    | _ => "//"
  ⟨declaration.parent ++ separator ++ declaration.name, declaration.parent_relation, declaration.parent⟩

end Anechoic.Model
```
