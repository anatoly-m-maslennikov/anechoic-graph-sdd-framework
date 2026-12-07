# Project Model Template Manifest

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
  project_name ++ " Project Model"
```

## Formal Validation

```lean
def project_model_manifest_validation {project_name : String} {shared_model : Model} :
    Validation .model (ProjectModel project_name shared_model) where
  check := fun _ =>
    Validation.require (!project_name.trimAscii.isEmpty) "Project Model owner must not be blank"
```
