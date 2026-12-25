---
Atom Family: SPEC
Atom ID: AN-S-5764
Concern:
  Subject: contains_recursively
  Path: Graph/Relation
  Relation: IS_INSTANTIATION_OF
Context:
  Template: derived_relation_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C234
  IS_REPLACEMENT_FOR:
  - AN-S-5764@1
  - AN-S-5764@2
State:
  Status: archived
  Version: 3
---

## Summary

contains_recursively

## Meaning

Relate a container to any member reached through one or more contains edges.
Materialize recursive containment in the DB.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5659
import Anechoic.Atoms.AN_S_5694
import Anechoic.Atoms.AN_S_5794
def contains_recursively : Relation where
  name := "contains_recursively"
  endpoints := [
    { source := { level := .model_entities_or_instances }
      target := { level := .model_entities_or_instances } }
  ]
  definition := .transitive_closure_of "contains"

def contains_recursively_parent : ModelRelationFact :=
  relation_model_parent contains_recursively
```
