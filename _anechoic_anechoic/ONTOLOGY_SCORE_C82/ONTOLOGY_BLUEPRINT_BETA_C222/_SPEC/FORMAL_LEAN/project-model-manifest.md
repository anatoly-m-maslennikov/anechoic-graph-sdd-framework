## Summary

Anechoic Model Manifest

## Meaning

The Anechoic Model inherits the Anechoic Canonical Model.
It owns the Model declarations specific to the Anechoic Project.

## Formal Manifest

```lean
def anechoic_project_model : ProjectModel "Anechoic" anechoic_model where
  inherits := anechoic_model
```
