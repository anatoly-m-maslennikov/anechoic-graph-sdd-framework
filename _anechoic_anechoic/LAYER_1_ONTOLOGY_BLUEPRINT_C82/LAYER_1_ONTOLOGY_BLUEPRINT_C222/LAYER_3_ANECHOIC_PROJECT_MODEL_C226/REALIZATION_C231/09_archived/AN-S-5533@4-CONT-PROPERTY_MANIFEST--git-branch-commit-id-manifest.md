---
Atom Family: SPEC
Atom ID: AN-S-5533
Concern:
  Subject: Commit ID
  Path: Graph/Node//Artifact//Git Artifact//Git Branch
  Relation: IS_PROPERTY_OF
Context:
  Template: property_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C231
  IS_REPLACEMENT_FOR:
  - AN-S-5533@1
  - AN-S-5533@2
  - AN-S-5533@3
State:
  Status: archived
  Version: 4
---

## Summary

Git Branch.Commit ID Manifest

## Meaning

Commit ID identifies the Git commit.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5431
import Anechoic.Atoms.AN_S_5534
import Anechoic.Atoms.AN_S_5550
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5824
namespace «Graph/Node//Artifact//Git Artifact//Git Branch»

def commit_id : PropertyManifest where
  property := ⟨"Commit ID"⟩
  subject := .owned (.node git_branch.ref)
  after := some ⟨some git_branch.ref, ["Ref Name"]⟩
  cardinality := exactly 1
  value := {
    format := String
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.predicate (fun value => is_git_object_id value = true) (fun _ => inferInstance))
  }

end «Graph/Node//Artifact//Git Artifact//Git Branch»
```
