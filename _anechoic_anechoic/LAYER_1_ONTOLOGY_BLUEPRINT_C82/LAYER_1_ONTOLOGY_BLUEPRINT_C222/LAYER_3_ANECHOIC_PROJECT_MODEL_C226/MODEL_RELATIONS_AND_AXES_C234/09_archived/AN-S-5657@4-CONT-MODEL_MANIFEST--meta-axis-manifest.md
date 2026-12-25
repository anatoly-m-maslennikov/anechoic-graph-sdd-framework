---
Atom Family: SPEC
Atom ID: AN-S-5657
Context:
  Template: model_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C234
  IS_REPLACEMENT_FOR:
  - AN-S-5657@1
  - AN-S-5657@2
  - AN-S-5657@3
State:
  Status: archived
  Version: 4
---

## Summary

Meta Axis Manifest

## Meaning

A Meta Axis classifies other Axes.
It is a narrower kind of Axis.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5530
import Anechoic.Atoms.AN_S_5795
import Anechoic.Atoms.AN_S_5823
import Anechoic.Atoms.AN_S_5825
def meta_axis : Manifest where
  name := "Meta Axis"
  parent := axis.parent_fact.source
  parent_relation := is_narrower_than
  axes := { authority := "SSOT", ontology_level := "Model" }
```
