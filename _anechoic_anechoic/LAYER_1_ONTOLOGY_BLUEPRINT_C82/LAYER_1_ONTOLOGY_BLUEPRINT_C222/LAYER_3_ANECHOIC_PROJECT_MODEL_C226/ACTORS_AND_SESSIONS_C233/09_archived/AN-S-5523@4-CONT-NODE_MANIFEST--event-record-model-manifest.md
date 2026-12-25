---
Atom Family: SPEC
Atom ID: AN-S-5523
Concern:
  Subject: Event Record
  Path: Graph/Node//Artifact//SSOT//Recorded
  Relation: IS_NARROWER_THAN
Context:
  Template: node_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C233
  IS_REPLACEMENT_FOR:
  - AN-S-5523@1
  - AN-S-5523@2
  - AN-S-5523@3
State:
  Status: archived
  Version: 4
---

## Summary

Event Record Model Manifest

## Meaning

An Event Record identifies an observed occurrence.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5664
import Anechoic.Atoms.AN_S_5686
import Anechoic.Atoms.AN_S_5693
import Anechoic.Atoms.AN_S_5795
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5823
def event_record : Node where
  ref := ⟨recorded.ref.name ++ "//Event Record"⟩
  properties := ["ID", "Happened At", "Inserted At"]
  authority := "SSOT"

def event_record_parent : ModelRelationFact :=
  ⟨event_record.ref.name, is_narrower_than, recorded.ref.name⟩
```
