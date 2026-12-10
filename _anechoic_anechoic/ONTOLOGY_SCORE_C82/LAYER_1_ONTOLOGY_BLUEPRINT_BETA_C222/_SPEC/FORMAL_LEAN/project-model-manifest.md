## Summary

Anechoic Model Manifest

## Meaning

The Anechoic Model inherits the Anechoic Canonical Model.
It owns the Model declarations specific to the Anechoic Project.
It uses the Model Manifest template in the Project Config family.

## Formal Manifest

```lean
def anechoic_project_model : ProjectModel "Anechoic" anechoic_model where
  inherits := anechoic_model
```
