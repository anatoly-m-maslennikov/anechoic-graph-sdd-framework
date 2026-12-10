## Summary

Project Model Type Manifest

## Meaning

A Project Model belongs to one Project and inherits its shared Model.
Local declarations and overrides follow the rules of Model inheritance.

## Formal Manifest

```lean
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
