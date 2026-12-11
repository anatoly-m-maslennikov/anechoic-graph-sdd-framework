---
Atom Family: SPEC
Atom ID: AN-S-5647
Concern:
  Subject: Graph
  Path: Model
  Relation: IS_CONTAINED_BY
Context:
  Template: model_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C227
  IS_REPLACEMENT_FOR:
  - AN-S-5647@1
  - AN-S-5647@2
  - AN-S-5647@3
State:
  Status: archived
  Version: 4
---

## Summary

Graph Manifest

## Meaning

The Graph describes what exists and how it works.
Its direct parent is the Anechoic Canonical Model.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5658
import Anechoic.Atoms.AN_S_5660
import Anechoic.Atoms.AN_S_5789
import Anechoic.Atoms.AN_S_5823
structure Graph where
  name : String

def graph : Graph where
  name := "Graph"

def graph_parent : ModelRelationFact :=
  ⟨graph.name, is_contained_by, anechoic_model.address⟩
```
