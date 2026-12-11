---
Atom Family: SPEC
Atom ID: AN-S-5530
Context:
  Template: model_manifest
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

General Manifest Template

## Meaning

A Manifest declares a named entry, its direct parent, and the Relation to that parent.
The Model tree uses these declarations. Concern provides navigation.
Model containment and parentage can connect any declared Model entries. The child selects its direct parent and Relation.

## Formal Manifest

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_manifest_relation_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

structure ManifestAxes where
  authority : String
  ontology_level : String

structure Manifest where
  name : String
  parent : String
  parent_relation : Relation
  axes : ManifestAxes

def model_parentage_separator : String := " is_parent_of "

def Manifest.parent_fact (manifest : Manifest) : ModelRelationFact :=
  let separator := match manifest.parent_relation.name with
    | "IS_CONTAINED_BY" => "/"
    | "IS_CHILD_OF" => model_parentage_separator
    | _ => "//"
  ⟨manifest.parent ++ separator ++ manifest.name, manifest.parent_relation, manifest.parent⟩

end Anechoic.Model
```
