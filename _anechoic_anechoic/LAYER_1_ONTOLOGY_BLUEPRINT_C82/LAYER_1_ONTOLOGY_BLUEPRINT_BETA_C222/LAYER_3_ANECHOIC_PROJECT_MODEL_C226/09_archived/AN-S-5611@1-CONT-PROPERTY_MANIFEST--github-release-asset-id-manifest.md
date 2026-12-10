---
Atom Family: SPEC
Atom ID: AN-S-5611
Concern:
  Subject: ID
  Path: Graph/Node//Artifact//GitHub Artifact//GitHub Release Asset
  Relation: IS_PROPERTY_OF
Context:
  Template: property_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C226
State:
  Status: archived
  Version: 1
---

## Summary

GitHub Release Asset.ID Manifest

## Meaning

ID is the numeric GitHub identifier for this record.

## Formal Manifest

```lean
namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Release Asset»

def id : PropertyManifest where
  property := ⟨"ID"⟩
  subject := .owned (.node github_release_asset.ref)
  cardinality := exactly 1
  value := {
    format := Nat
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.predicate (fun value => 0 < value) (fun _ => inferInstance))
  }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Release Asset»
```
