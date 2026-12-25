---
Atom Family: SPEC
Atom ID: AN-S-5521
Concern:
  Subject: ID
  Path: Graph/Node//Artifact//SSOT//Recorded//Event Record
  Relation: IS_PROPERTY_OF
Context:
  Template: property_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C233
  IS_REPLACEMENT_FOR:
  - AN-S-5521@1
  - AN-S-5521@2
  - AN-S-5521@3
State:
  Status: archived
  Version: 4
---

## Summary

Graph/Node//Artifact//SSOT//Recorded//Event Record.ID Manifest

## Meaning

ID identifies the Event Record.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5431
import Anechoic.Atoms.AN_S_5523
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5824
namespace «Graph/Node//Artifact//SSOT//Recorded//Event Record»

def id : PropertyManifest where
  property := ⟨"ID"⟩
  subject := .owned (.node event_record.ref)
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//SSOT//Recorded//Event Record»
```
