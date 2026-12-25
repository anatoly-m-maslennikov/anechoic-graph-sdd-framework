---
Atom Family: SPEC
Atom ID: AN-S-5544
Concern:
  Subject: Parent IDs
  Path: Graph/Node//Artifact//Git Artifact//Git Commit
  Relation: IS_PROPERTY_OF
Context:
  Template: property_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C231
  IS_REPLACEMENT_FOR:
  - AN-S-5544@1
State:
  Status: archived
  Version: 2
---

## Summary

Git Commit.Parent IDs Manifest

## Meaning

Parent IDs identify the parent commits in order. A root commit has zero parents.

## Formal Manifest

```lean
namespace «Graph/Node//Artifact//Git Artifact//Git Commit»

def parent_ids : PropertyManifest where
  property := ⟨"Parent IDs"⟩
  subject := .owned (.node git_commit.ref)
  after := some ⟨some git_commit.ref, ["Tree ID"]⟩
  cardinality := exactly 1
  value := {
    format := String
    cardinality := ⟨0, none⟩
    authority := some "SSOT"
    rule := some (.predicate (fun value => is_git_object_id value = true) (fun _ => inferInstance))
  }

end «Graph/Node//Artifact//Git Artifact//Git Commit»
```
