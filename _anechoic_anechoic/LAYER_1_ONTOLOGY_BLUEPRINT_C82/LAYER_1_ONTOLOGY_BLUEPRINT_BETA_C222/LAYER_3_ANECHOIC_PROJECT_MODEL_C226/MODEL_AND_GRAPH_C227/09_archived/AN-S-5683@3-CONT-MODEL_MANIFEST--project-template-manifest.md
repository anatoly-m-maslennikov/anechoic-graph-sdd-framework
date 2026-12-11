---
Atom Family: SPEC
Atom ID: AN-S-5683
Context:
  Template: model_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C227
  IS_REPLACEMENT_FOR:
  - AN-S-5683@1
  - AN-S-5683@2
State:
  Status: archived
  Version: 3
---

## Summary

Project Template Manifest

## Meaning

A Project holds the Atoms, Components, and Relations governed by its Model.
Its own Project Model is optional.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5660
import Anechoic.Atoms.AN_S_5681
structure Project (shared_model : Model) where
  project_name : String
  project_model : Option (ProjectModel project_name shared_model) := none

def Project.name {shared_model : Model} (project : Project shared_model) : String :=
  project.project_name ++ " Project"

def Project.effective_model_name {shared_model : Model} (project : Project shared_model) : String :=
  project.project_model.elim shared_model.name ProjectModel.name
```
