---
Atom Family: SPEC
Atom ID: AN-S-5576
Concern:
  Subject: Repository Location
  Path: Graph/Node//Artifact//Git Artifact//Git Worktree
  Relation: IS_PROPERTY_OF
Context:
  Template: property_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C231
  IS_REPLACEMENT_FOR:
  - AN-S-5576@1
  - AN-S-5576@2
  - AN-S-5576@3
State:
  Status: archived
  Version: 4
---

## Summary

Git Worktree.Repository Location Manifest

## Meaning

Repository Location identifies the relevant local repository or remote address.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5431
import Anechoic.Atoms.AN_S_5574
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5824
namespace «Graph/Node//Artifact//Git Artifact//Git Worktree»

def repository_location : PropertyManifest where
  property := ⟨"Repository Location"⟩
  subject := .owned (.node git_worktree.ref)
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//Git Artifact//Git Worktree»
```
