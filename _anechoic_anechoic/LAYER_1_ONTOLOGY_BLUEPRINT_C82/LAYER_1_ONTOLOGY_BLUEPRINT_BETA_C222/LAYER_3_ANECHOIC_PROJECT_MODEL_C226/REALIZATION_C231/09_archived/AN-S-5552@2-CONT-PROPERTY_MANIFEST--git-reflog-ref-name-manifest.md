---
Atom Family: SPEC
Atom ID: AN-S-5552
Concern:
  Subject: Ref Name
  Path: Graph/Node//Artifact//Git Artifact//Git Reflog
  Relation: IS_PROPERTY_OF
Context:
  Template: property_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C231
  IS_REPLACEMENT_FOR:
  - AN-S-5552@1
State:
  Status: archived
  Version: 2
---

## Summary

Git Reflog.Ref Name Manifest

## Meaning

Ref Name identifies the recorded ref.

## Formal Manifest

```lean
namespace «Graph/Node//Artifact//Git Artifact//Git Reflog»

def ref_name : PropertyManifest where
  property := ⟨"Ref Name"⟩
  subject := .owned (.node git_reflog.ref)
  after := some ⟨some git_reflog.ref, ["Repository Location"]⟩
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//Git Artifact//Git Reflog»
```
