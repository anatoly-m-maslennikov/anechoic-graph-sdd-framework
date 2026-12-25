---
Atom Family: SPEC
Atom ID: AN-S-5782
Concern:
  Subject: imports
  Path: Graph/Relation
  Relation: IS_INSTANTIATION_OF
Context:
  Template: derived_relation_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C234
  IS_REPLACEMENT_FOR:
  - AN-S-5782@5
  - AN-S-5782@4
  - AN-S-5782@1
  - AN-S-5782@2
  - AN-S-5782@3
State:
  Status: active
  Version: 6
---

## Summary

imports

## Meaning

Relate the importing Package to the Package it imports.
Derive the edge from a resolved import occurrence.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.REALIZATION_C231.model_declaration_package_model_address_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_declaration_is_instantiation_of
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_declaration_relation_declarations
namespace Anechoic.RelationModel
open Anechoic.Model

def imports : Relation where
  name := "imports"
  endpoints := [
    { source := { level := .instances, allowed_types := [package_model_address] }
      target := { level := .instances, allowed_types := [package_model_address] } }
  ]
  definition := .from_evidence "AN-S-4861"

def imports_parent : ModelRelationFact :=
  relation_model_parent imports

end Anechoic.RelationModel
```
