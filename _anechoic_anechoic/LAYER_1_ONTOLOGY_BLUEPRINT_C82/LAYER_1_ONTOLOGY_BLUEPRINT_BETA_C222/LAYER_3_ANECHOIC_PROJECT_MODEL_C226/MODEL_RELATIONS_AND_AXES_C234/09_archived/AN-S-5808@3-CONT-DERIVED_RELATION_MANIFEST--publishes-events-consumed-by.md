---
Atom Family: SPEC
Atom ID: AN-S-5808
Concern:
  Subject: publishes_events_consumed_by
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
  - AN-S-5808@1
  - AN-S-5808@2
State:
  Status: archived
  Version: 3
---

## Summary

publishes_events_consumed_by

## Meaning

Relate a publishing Package to a consuming Package.
Their evidence binds the same event type and channel.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5659
import Anechoic.Atoms.AN_S_5694
import Anechoic.Atoms.AN_S_5794
def publishes_events_consumed_by : Relation where
  name := "publishes_events_consumed_by"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Structure/Package"] }
      target := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Structure/Package"] } }
  ]
  definition := .from_evidence "AN-S-4876"

def publishes_events_consumed_by_parent : ModelRelationFact :=
  relation_model_parent publishes_events_consumed_by
```
