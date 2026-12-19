---
Atom Family: SPEC
Atom ID: AN-S-5657
Context:
  Template: model_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C234
  IS_REPLACEMENT_FOR:
  - AN-S-5657@4
  - AN-S-5657@1
  - AN-S-5657@2
  - AN-S-5657@3
State:
  Status: active
  Version: 5
---

## Summary

Meta Axis Declaration

## Meaning

A Meta Axis classifies other Axes.
It is a narrower kind of Axis.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.DECLARATIONS_AND_TEMPLATES_C228.model_declaration_general_declaration_template
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_declaration_is_narrower_than
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_declaration_relation_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_declaration_axis_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

def meta_axis : Declaration where
  name := "Meta Axis"
  parent := axis.parent_fact.source
  parent_relation := is_narrower_than
  axes := { authority := "SSOT", ontology_level := "Model" }

end Anechoic.Model
```
