---
Atom Family: SPEC
Atom ID: AN-S-5520
Concern:
  Subject: Happened At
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
  - AN-S-5520@1
  - AN-S-5520@2
  - AN-S-5520@3
State:
  Status: archived
  Version: 4
---

## Summary

Graph/Node//Artifact//SSOT//Recorded//Event Record.Happened At Manifest

## Meaning

Happened At records when the occurrence happened.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5431
import Anechoic.Atoms.AN_S_5523
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5824
namespace «Graph/Node//Artifact//SSOT//Recorded//Event Record»

def happened_at : PropertyManifest where
  property := ⟨"Happened At"⟩
  subject := .owned (.node event_record.ref)
  after := some ⟨some event_record.ref, ["ID"]⟩
  cardinality := exactly 1
  value := {
    format := String
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.predicate (fun value =>
      (Std.Time.ZonedDateTime.fromISO8601String value).isOk = true) (fun _ => inferInstance))
  }

end «Graph/Node//Artifact//SSOT//Recorded//Event Record»
```
