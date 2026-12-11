---
Atom Family: SPEC
Atom ID: AN-S-5680
Context:
  Template: model_manifest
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

Anechoic Model Manifest

## Meaning

The Anechoic Model inherits the Anechoic Canonical Model.
It owns the Model declarations specific to the Anechoic Project.
It uses the Model Manifest template in the Project Config family.

## Formal Manifest

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_anechoic_canonical_model_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_model_template_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_project_model_type_manifest
namespace Anechoic.Model

def anechoic_project_model : ProjectModel "Anechoic" anechoic_model where
  inherits := anechoic_model

end Anechoic.Model
```
