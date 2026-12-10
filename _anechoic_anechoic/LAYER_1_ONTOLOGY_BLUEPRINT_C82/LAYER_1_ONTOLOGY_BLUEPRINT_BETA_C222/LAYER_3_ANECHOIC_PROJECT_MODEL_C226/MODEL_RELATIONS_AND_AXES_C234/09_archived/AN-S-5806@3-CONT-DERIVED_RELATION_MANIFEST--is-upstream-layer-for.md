---
Atom Family: SPEC
Atom ID: AN-S-5806
Concern:
  Subject: is_upstream_layer_for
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
  - AN-S-5806@1
  - AN-S-5806@2
State:
  Status: archived
  Version: 3
---

## Summary

is_upstream_layer_for

## Meaning

Relate a Package to a higher-layer sibling in the same ordered group.
Derive the edge from the declared layer order.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5659
import Anechoic.Atoms.AN_S_5694
import Anechoic.Atoms.AN_S_5794
def is_upstream_layer_for : Relation where
  name := "is_upstream_layer_for"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Structure/Package"] }
      target := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Structure/Package"] } }
  ]
  definition := .from_evidence "AN-S-4866"

def is_upstream_layer_for_parent : ModelRelationFact :=
  relation_model_parent is_upstream_layer_for
```
