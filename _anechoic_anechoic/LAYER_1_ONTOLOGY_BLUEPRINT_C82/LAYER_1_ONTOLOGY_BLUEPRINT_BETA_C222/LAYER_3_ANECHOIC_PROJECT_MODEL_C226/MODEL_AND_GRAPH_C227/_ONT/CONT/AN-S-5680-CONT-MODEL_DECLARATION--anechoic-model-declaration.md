---
Atom Family: SPEC
Atom ID: AN-S-5680
Context:
  Template: model_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C227
  IS_REPLACEMENT_FOR:
  - AN-S-5680@3
  - AN-S-5680@1
  - AN-S-5680@2
State:
  Status: active
  Version: 4
---

## Summary

Anechoic Model Declaration

## Meaning

The Anechoic Model inherits the Anechoic Canonical Model.
It owns the Model declarations specific to the Anechoic Project.
It uses the Model Declaration template in the Project Config family.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_anechoic_canonical_model_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_model_template_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_project_model_type_declaration
namespace Anechoic.Model

def anechoic_project_model : ProjectModel "Anechoic" anechoic_model where
  inherits := anechoic_model

end Anechoic.Model
```
