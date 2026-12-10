---
Atom Family: SPEC
Atom ID: AN-S-5548
Concern:
  Subject: Repository Location
  Path: Graph/Node//Artifact//Git Artifact//Git Index
  Relation: IS_PROPERTY_OF
Context:
  Template: property_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C231
  IS_REPLACEMENT_FOR:
  - AN-S-5548@1
State:
  Status: archived
  Version: 2
---

## Summary

Git Index.Repository Location Manifest

## Meaning

Repository Location identifies the relevant local repository or remote address.

## Formal Manifest

```lean
namespace «Graph/Node//Artifact//Git Artifact//Git Index»

def repository_location : PropertyManifest where
  property := ⟨"Repository Location"⟩
  subject := .owned (.node git_index.ref)
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//Git Artifact//Git Index»
```
