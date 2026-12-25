---
Atom Family: SPEC
Atom ID: AN-S-5554
Concern:
  Subject: Worktree Path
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
  - AN-S-5554@1
  - AN-S-5554@2
  - AN-S-5554@3
State:
  Status: archived
  Version: 4
---

## Summary

Git Reflog.Worktree Path Manifest

## Meaning

Worktree Path identifies the Worktree for a per-Worktree ref.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5431
import Anechoic.Atoms.AN_S_5551
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5824
namespace «Graph/Node//Artifact//Git Artifact//Git Reflog»

def worktree_path : PropertyManifest where
  property := ⟨"Worktree Path"⟩
  subject := .owned (.node git_reflog.ref)
  after := some ⟨some git_reflog.ref, ["Ref Name"]⟩
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//Git Artifact//Git Reflog»
```
