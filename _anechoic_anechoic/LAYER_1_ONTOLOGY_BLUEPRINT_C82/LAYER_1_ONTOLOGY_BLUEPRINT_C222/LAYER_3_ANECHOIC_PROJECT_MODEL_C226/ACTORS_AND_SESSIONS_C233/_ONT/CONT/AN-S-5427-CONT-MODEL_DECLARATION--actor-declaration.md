---
Atom Family: SPEC
Atom ID: AN-S-5427
Concern:
  Subject: Actor
  Path: Model
  Relation: IS_CONTAINED_BY
Context:
  Template: model_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C233
  IS_REPLACEMENT_FOR:
  - AN-S-5427@4
  - AN-S-5427@1
  - AN-S-5427@2
  - AN-S-5427@3
State:
  Status: active
  Version: 5
---

## Summary

Actor Declaration

## Meaning

An Actor participates in Project work.
It describes who takes part.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_anechoic_canonical_model_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_model_template_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_declaration_is_contained_by
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_declaration_relation_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

def actor_parent : ModelRelationFact :=
  ⟨"Actor", is_contained_by, anechoic_model.address⟩

end Anechoic.Model
```
