---
Atom Family: SPEC
Atom ID: AN-S-5647
Concern:
  Subject: Graph
  Path: Model
  Relation: IS_CONTAINED_BY
Context:
  Template: model_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C227
  IS_REPLACEMENT_FOR:
  - AN-S-5647@4
  - AN-S-5647@1
  - AN-S-5647@2
  - AN-S-5647@3
State:
  Status: active
  Version: 5
---

## Summary

Graph Declaration

## Meaning

The Graph describes what exists and how it works.
Its direct parent is the Anechoic Canonical Model.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_anechoic_canonical_model_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_model_template_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_declaration_is_contained_by
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_declaration_relation_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

structure Graph where
  name : String

end Anechoic.Model

namespace Anechoic.Model
open Anechoic.RelationModel

def graph : Graph where
  name := "Graph"

def graph_parent : ModelRelationFact :=
  ⟨graph.name, is_contained_by, anechoic_model.address⟩

end Anechoic.Model
```
