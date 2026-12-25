---
Atom Family: SPEC
Atom ID: AN-S-5769
Concern:
  Subject: has_endpoints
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
  - AN-S-5769@1
  - AN-S-5769@2
  - AN-S-5769@3
State:
  Status: archived
  Version: 4
---

## Summary

has_endpoints

## Meaning

Relate a Component to the API Endpoints it directly owns.
The Endpoint Parent supplies the ownership.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5794
import Anechoic.Atoms.AN_S_5823
def has_endpoints : Relation where
  name := "has_endpoints"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Component"] }
      target := { level := .instances, allowed_types := ["API Endpoint"] } }
  ]
  definition := .from_evidence "Component Endpoint References"

def has_endpoints_parent : ModelRelationFact :=
  relation_model_parent has_endpoints
```
