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
State:
  Status: archived
  Version: 2
---

## Summary

Graph Manifest

## Meaning

The Graph describes what exists and how it works.
Its direct parent is the Anechoic Canonical Model.

## Formal Manifest

```lean
structure Graph where
  name : String

def graph : Graph where
  name := "Graph"

def graph_parent : ModelRelationFact :=
  ⟨graph.name, is_contained_by, anechoic_model.address⟩
```
