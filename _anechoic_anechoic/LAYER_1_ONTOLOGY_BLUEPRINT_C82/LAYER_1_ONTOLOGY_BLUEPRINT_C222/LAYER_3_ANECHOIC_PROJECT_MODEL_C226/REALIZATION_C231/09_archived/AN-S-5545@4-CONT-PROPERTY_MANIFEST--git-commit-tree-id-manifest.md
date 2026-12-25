---
Atom Family: SPEC
Atom ID: AN-S-5545
Concern:
  Subject: Tree ID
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
  - AN-S-5545@1
  - AN-S-5545@2
  - AN-S-5545@3
State:
  Status: archived
  Version: 4
---

## Summary

Git Commit.Tree ID Manifest

## Meaning

Tree ID identifies the root snapshot of this commit.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5431
import Anechoic.Atoms.AN_S_5542
import Anechoic.Atoms.AN_S_5550
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5824
namespace «Graph/Node//Artifact//Git Artifact//Git Commit»

def tree_id : PropertyManifest where
  property := ⟨"Tree ID"⟩
  subject := .owned (.node git_commit.ref)
  after := some ⟨some git_commit.ref, ["Object ID"]⟩
  cardinality := exactly 1
  value := {
    format := String
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.predicate (fun value => is_git_object_id value = true) (fun _ => inferInstance))
  }

end «Graph/Node//Artifact//Git Artifact//Git Commit»
```
