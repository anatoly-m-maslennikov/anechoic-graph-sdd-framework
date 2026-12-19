---
Atom Family: SPEC
Atom ID: AN-S-5827
Context:
  Template: model_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C234
  IS_REPLACEMENT_FOR:
  - AN-S-5827@1
State:
  Status: active
  Version: 2
---

## Summary

Relation Placement

## Meaning

Place the Relation classifier under Graph.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_graph_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_declaration_is_contained_by
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_declaration_relation_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

def relation_parent : ModelRelationFact :=
  ⟨relation_classifier, is_contained_by, "Graph"⟩

end Anechoic.Model
```
