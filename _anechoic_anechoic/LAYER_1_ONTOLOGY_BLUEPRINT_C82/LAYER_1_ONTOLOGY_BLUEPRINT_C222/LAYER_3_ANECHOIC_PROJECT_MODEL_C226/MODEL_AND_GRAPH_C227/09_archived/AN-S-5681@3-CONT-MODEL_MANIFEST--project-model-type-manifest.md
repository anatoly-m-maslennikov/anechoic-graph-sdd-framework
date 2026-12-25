---
Atom Family: SPEC
Atom ID: AN-S-5681
Context:
  Template: model_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C227
  IS_REPLACEMENT_FOR:
  - AN-S-5681@1
  - AN-S-5681@2
State:
  Status: archived
  Version: 3
---

## Summary

Project Model Type Manifest

## Meaning

A Project Model belongs to one Project and inherits its shared Model.
Local declarations and overrides follow the rules of Model inheritance.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5660
structure ProjectModel (project_name : String) (shared_model : Model) where
  inherits : Model
  inherits_shared_model : inherits = shared_model := by rfl

def ProjectModel.name {project_name : String} {shared_model : Model}
    (_project_model : ProjectModel project_name shared_model) : String :=
  project_name ++ " Model"

def ProjectModel.address {project_name : String} {shared_model : Model}
    (_project_model : ProjectModel project_name shared_model) : String :=
  "ProjectModel"
```
