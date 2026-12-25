---
Atom Family: SPEC
Atom ID: AN-S-5680
Context:
  Template: model_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C227
  IS_REPLACEMENT_FOR:
  - AN-S-5680@1
  - AN-S-5680@2
State:
  Status: archived
  Version: 3
---

## Summary

Anechoic Model Manifest

## Meaning

The Anechoic Model inherits the Anechoic Canonical Model.
It owns the Model declarations specific to the Anechoic Project.
It uses the Model Manifest template in the Project Config family.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5658
import Anechoic.Atoms.AN_S_5660
import Anechoic.Atoms.AN_S_5681
def anechoic_project_model : ProjectModel "Anechoic" anechoic_model where
  inherits := anechoic_model
```
