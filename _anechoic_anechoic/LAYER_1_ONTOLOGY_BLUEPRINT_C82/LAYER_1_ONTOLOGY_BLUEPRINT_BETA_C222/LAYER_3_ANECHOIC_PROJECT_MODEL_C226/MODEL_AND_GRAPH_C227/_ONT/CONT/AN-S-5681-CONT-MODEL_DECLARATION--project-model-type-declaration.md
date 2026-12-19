---
Atom Family: SPEC
Atom ID: AN-S-5681
Context:
  Template: model_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C227
  IS_REPLACEMENT_FOR:
  - AN-S-5681@3
  - AN-S-5681@1
  - AN-S-5681@2
State:
  Status: active
  Version: 4
---

## Summary

Project Model Type Declaration

## Meaning

A Project Model belongs to one Project and inherits its shared Model.
Local declarations and overrides follow the rules of Model inheritance.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_model_template_declaration
namespace Anechoic.Model

structure ProjectModel (project_name : String) (shared_model : Model) where
  inherits : Model
  inherits_shared_model : inherits = shared_model := by rfl

def ProjectModel.name {project_name : String} {shared_model : Model}
    (_project_model : ProjectModel project_name shared_model) : String :=
  project_name ++ " Model"

def ProjectModel.address {project_name : String} {shared_model : Model}
    (_project_model : ProjectModel project_name shared_model) : String :=
  "ProjectModel"

end Anechoic.Model
```
