---
Atom Family: SPEC
Atom ID: AN-S-5580
Concern:
  Subject: ID
  Path: Graph/Node//Artifact//GitHub Artifact//GitHub Check Run
  Relation: IS_PROPERTY_OF
Context:
  Template: property_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C231
  IS_REPLACEMENT_FOR:
  - AN-S-5580@1
  - AN-S-5580@2
  - AN-S-5580@3
State:
  Status: archived
  Version: 4
---

## Summary

GitHub Check Run.ID Manifest

## Meaning

ID is the numeric GitHub identifier for this record.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5431
import Anechoic.Atoms.AN_S_5581
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5824
namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Check Run»

def id : PropertyManifest where
  property := ⟨"ID"⟩
  subject := .owned (.node github_check_run.ref)
  cardinality := exactly 1
  value := {
    format := Nat
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.predicate (fun value => 0 < value) (fun _ => inferInstance))
  }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Check Run»
```
