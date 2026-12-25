---
Atom Family: SPEC
Atom ID: AN-S-5790
Concern:
  Subject: is_derived_from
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
  - AN-S-5790@4
  - AN-S-5790@1
  - AN-S-5790@2
  - AN-S-5790@3
State:
  Status: active
  Version: 5
---

## Summary

is_derived_from

## Meaning

Relate a derived Artifact to the Carrier content it used.
The target identifies the exact source content version.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_declaration_is_instantiation_of
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_declaration_relation_declarations
namespace Anechoic.RelationModel
open Anechoic.Model

def is_derived_from : Relation where
  name := "is_derived_from"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Graph/Node//Artifact//Derived"] }
      target := { level := .instances, allowed_types := ["Carrier"], reference_form := some "exact_source_content_version" } }
  ]
  definition := .from_evidence "AN-S-2680"

def is_derived_from_parent : ModelRelationFact :=
  relation_model_parent is_derived_from

end Anechoic.RelationModel
```
