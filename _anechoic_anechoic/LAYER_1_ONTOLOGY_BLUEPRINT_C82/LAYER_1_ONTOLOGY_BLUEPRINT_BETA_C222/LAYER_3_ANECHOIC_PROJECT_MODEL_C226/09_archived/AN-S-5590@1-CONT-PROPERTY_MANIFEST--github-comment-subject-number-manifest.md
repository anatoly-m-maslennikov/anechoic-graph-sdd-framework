---
Atom Family: SPEC
Atom ID: AN-S-5590
Concern:
  Subject: Subject Number
  Path: Graph/Node//Artifact//GitHub Artifact//GitHub Comment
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

GitHub Comment.Subject Number Manifest

## Meaning

Subject Number identifies the issue or pull request within the repository.

## Formal Manifest

```lean
namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Comment»

def subject_number : PropertyManifest where
  property := ⟨"Subject Number"⟩
  subject := .owned (.node github_comment.ref)
  after := some ⟨some github_comment.ref, ["Kind"]⟩
  cardinality := exactly 1
  value := {
    format := Nat
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.predicate (fun value => 0 < value) (fun _ => inferInstance))
  }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Comment»
```
