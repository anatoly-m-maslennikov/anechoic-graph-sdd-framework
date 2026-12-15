---
Atom Family: SPEC
Atom ID: AN-S-5658
Context:
  Template: model_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C227
  IS_REPLACEMENT_FOR:
  - AN-S-5658@4
  - AN-S-5658@3
  - AN-S-5658@1
  - AN-S-5658@2
State:
  Status: active
  Version: 5
---

## Summary

Anechoic Canonical Model Manifest

## Meaning

The Anechoic Canonical Model is the root of the ontology.
Each entity has one local name, unique within its parent namespace.
The same local name can occur on separate branches. Along one parent chain, each name occurs only once.
Its qualified name identifies it and supplies the source of its direct parent relation.
The canonical root uses the Model template.

## Formal Manifest

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_model_template_manifest
namespace Anechoic.Model

def anechoic_model : Model where
  name := "Anechoic Canonical Model"
  address := "Model"

end Anechoic.Model
```
