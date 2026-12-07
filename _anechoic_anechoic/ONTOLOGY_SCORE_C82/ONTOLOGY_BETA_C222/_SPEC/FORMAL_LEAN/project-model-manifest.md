# Anechoic Project Model Manifest

## Meaning

The Anechoic Project Model inherits the Anechoic Model.
It owns the Model declarations specific to the Anechoic Project.

## Formal Manifest

```lean
def anechoic_project_model : ProjectModel "Anechoic" anechoic_model where
  inherits := anechoic_model
```

## Formal Validation

```lean
#guard (project_model_manifest_validation.check anechoic_project_model).isNone

theorem anechoic_project_model_name :
    anechoic_project_model.name = "Anechoic Project Model" := rfl
```
