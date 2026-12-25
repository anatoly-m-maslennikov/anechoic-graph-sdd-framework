---
Atom Family: SPEC
Atom ID: AN-S-5810
Concern:
  Subject: SERVES
  Path: Graph/Relation
  Relation: IS_INSTANTIATION_OF
Context:
  Template: relation_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C234
  IS_REPLACEMENT_FOR:
  - AN-S-5810@4
  - AN-S-5810@1
  - AN-S-5810@2
  - AN-S-5810@3
State:
  Status: active
  Version: 5
---

## Summary

SERVES

## Meaning

Relate an Applicable Principle or Project Contract to its governing purpose.
The target is an admitted Project Declaration or Project Goal.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_declaration_is_instantiation_of
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_declaration_relation_declarations
namespace Anechoic.RelationModel
open Anechoic.Model

def serves : Relation where
  name := "SERVES"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification//Applicable Principle", "Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification//Contract//Project Contract"] }
      target := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification//Declaration//Project Declaration", "Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification//Purpose//Project Goal"] } }
  ]
  definition := .ssot

def serves_parent : ModelRelationFact :=
  relation_model_parent serves

end Anechoic.RelationModel
```
