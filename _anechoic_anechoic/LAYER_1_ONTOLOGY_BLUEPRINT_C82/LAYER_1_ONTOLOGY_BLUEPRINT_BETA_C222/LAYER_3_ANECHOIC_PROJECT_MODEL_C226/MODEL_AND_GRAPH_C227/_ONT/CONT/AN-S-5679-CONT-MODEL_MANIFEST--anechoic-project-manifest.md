---
Atom Family: SPEC
Atom ID: AN-S-5679
Context:
  Template: model_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C227
  IS_REPLACEMENT_FOR:
  - AN-S-5679@3
  - AN-S-5679@1
  - AN-S-5679@2
State:
  Status: active
  Version: 4
---

## Summary

Anechoic Project Manifest

## Meaning

The Anechoic Project holds the Atoms, Components, and Relations of this project.
It uses the Anechoic Model.

## Formal Manifest

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_anechoic_canonical_model_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_anechoic_model_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_project_model_type_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_project_template_manifest
namespace Anechoic.Model

def anechoic_project : Project anechoic_model where
  project_name := "Anechoic"
  project_model := some anechoic_project_model

end Anechoic.Model
```
