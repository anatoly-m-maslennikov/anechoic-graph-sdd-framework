---
Atom Family: SPEC
Atom ID: AN-S-5826
Context:
  Template: model_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C227
  IS_REPLACEMENT_FOR:
  - AN-S-5826@1
State:
  Status: active
  Version: 2
---

## Summary

Lean eDSL Placement

## Meaning

Place the Lean eDSL under the Canonical Model.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_anechoic_canonical_model_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_model_template_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_declaration_is_contained_by
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_declaration_relation_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

def anechoic_lean_edsl_parent : ModelRelationFact :=
  ⟨"Model/Anechoic Lean eDSL", is_contained_by, anechoic_model.address⟩

end Anechoic.Model
```
