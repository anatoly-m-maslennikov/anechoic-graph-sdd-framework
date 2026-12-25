---
Atom Family: SPEC
Atom ID: AN-S-5683
Context:
  Template: model_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C227
  IS_REPLACEMENT_FOR:
  - AN-S-5683@3
  - AN-S-5683@1
  - AN-S-5683@2
State:
  Status: active
  Version: 4
---

## Summary

Project Template Declaration

## Meaning

A Project holds the Atoms, Components, and Relations governed by its Model.
Its own Project Model is optional.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_model_template_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_project_model_type_declaration
namespace Anechoic.Model

structure Project (shared_model : Model) where
  project_name : String
  project_model : Option (ProjectModel project_name shared_model) := none

def Project.name {shared_model : Model} (project : Project shared_model) : String :=
  project.project_name ++ " Project"

def Project.effective_model_name {shared_model : Model} (project : Project shared_model) : String :=
  project.project_model.elim shared_model.name ProjectModel.name

end Anechoic.Model
```
