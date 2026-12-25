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
  - AN-S-5544@2
  - AN-S-5544@3
State:
  Status: archived
  Version: 4
---

## Summary

Git Commit.Parent IDs Manifest

## Meaning

Parent IDs identify the parent commits in order. A root commit has zero parents.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5431
import Anechoic.Atoms.AN_S_5542
import Anechoic.Atoms.AN_S_5550
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5824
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
