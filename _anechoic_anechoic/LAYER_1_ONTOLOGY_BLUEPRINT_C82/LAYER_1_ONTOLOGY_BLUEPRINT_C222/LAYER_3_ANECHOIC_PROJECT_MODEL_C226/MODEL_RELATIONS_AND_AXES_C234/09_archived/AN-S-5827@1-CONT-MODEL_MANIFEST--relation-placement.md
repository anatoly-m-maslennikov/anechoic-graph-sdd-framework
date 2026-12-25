---
Atom Family: SPEC
Atom ID: AN-S-5827
Context:
  Template: model_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C234
State:
  Status: archived
  Version: 1
---

## Summary

Relation Placement

## Meaning

Place the Relation classifier under Graph.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5647
import Anechoic.Atoms.AN_S_5789
import Anechoic.Atoms.AN_S_5823
def relation_parent : ModelRelationFact :=
  ⟨relation_classifier, is_contained_by, "Graph"⟩
```
