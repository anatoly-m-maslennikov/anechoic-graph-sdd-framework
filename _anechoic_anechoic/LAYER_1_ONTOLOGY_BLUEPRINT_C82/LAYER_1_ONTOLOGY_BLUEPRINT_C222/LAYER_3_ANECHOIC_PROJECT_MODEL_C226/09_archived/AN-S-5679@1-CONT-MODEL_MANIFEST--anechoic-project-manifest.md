---
Atom Family: SPEC
Atom ID: AN-S-5679
Context:
  Template: model_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C226
State:
  Status: archived
  Version: 1
---

## Summary

Anechoic Project Manifest

## Meaning

The Anechoic Project holds the Atoms, Components, and Relations of this project.
It uses the Anechoic Model.

## Formal Manifest

```lean
def anechoic_project : Project anechoic_model where
  project_name := "Anechoic"
  project_model := some anechoic_project_model
```
