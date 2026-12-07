# Anechoic Project Manifest

## Meaning

The Anechoic Project holds the Atoms, Components, and Relations of this project.
It uses the Anechoic Project Model.

## Formal Manifest

```lean
def anechoic_project : Project anechoic_model where
  project_name := "Anechoic"
  project_model := some anechoic_project_model
```

## Formal Validation

```lean
#guard (project_manifest_validation.check anechoic_project).isNone

theorem anechoic_project_name :
    anechoic_project.name = "Anechoic Project" := rfl

theorem anechoic_project_uses_its_project_model :
    anechoic_project.effective_model_name = anechoic_project_model.name := rfl
```
