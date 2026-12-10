---
Atom Family: SPEC
Atom ID: AN-S-5699
Concern:
  Subject: Last Updated
  Path: Graph/Node//Ephemeral//Session Context
  Relation: IS_PROPERTY_OF
Context:
  Template: property_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C233
  IS_REPLACEMENT_FOR:
  - AN-S-5699@1
  - AN-S-5699@2
State:
  Status: archived
  Version: 3
---

## Summary

Graph/Node//Ephemeral//Session Context.Last Updated Manifest

## Meaning

Last Updated records when the context last changed.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5431
import Anechoic.Atoms.AN_S_5664
import Anechoic.Atoms.AN_S_5686
import Anechoic.Atoms.AN_S_5701
namespace «Graph/Node//Ephemeral//Session Context»

def last_updated : PropertyManifest where
  property := ⟨"Last Updated"⟩
  subject := .owned (.node session_context.ref)
  after := some ⟨some session_context.ref, ["Created At"]⟩
  value := {
    format := String
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.predicate (fun value =>
      (Std.Time.ZonedDateTime.fromISO8601String value).isOk = true) (fun _ => inferInstance))
  }

end «Graph/Node//Ephemeral//Session Context»
```
