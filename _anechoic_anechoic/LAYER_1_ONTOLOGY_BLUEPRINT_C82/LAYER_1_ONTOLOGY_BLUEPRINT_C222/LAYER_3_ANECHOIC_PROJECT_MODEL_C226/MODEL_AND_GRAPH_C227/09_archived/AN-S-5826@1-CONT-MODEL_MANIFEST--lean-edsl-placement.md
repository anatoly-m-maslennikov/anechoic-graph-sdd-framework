---
Atom Family: SPEC
Atom ID: AN-S-5826
Context:
  Template: model_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C227
State:
  Status: archived
  Version: 1
---

## Summary

Lean eDSL Placement

## Meaning

Place the Lean eDSL under the Canonical Model.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5658
import Anechoic.Atoms.AN_S_5660
import Anechoic.Atoms.AN_S_5789
import Anechoic.Atoms.AN_S_5823
def anechoic_lean_edsl_parent : ModelRelationFact :=
  ⟨"Model/Anechoic Lean eDSL", is_contained_by, anechoic_model.address⟩
```
