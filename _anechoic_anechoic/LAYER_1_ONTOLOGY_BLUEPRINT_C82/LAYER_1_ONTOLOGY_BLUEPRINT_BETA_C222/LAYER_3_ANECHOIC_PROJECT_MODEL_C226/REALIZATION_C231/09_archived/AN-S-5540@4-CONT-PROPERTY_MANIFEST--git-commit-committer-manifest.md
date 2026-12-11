---
Atom Family: SPEC
Atom ID: AN-S-5540
Concern:
  Subject: Committer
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
  - AN-S-5540@1
  - AN-S-5540@2
  - AN-S-5540@3
State:
  Status: archived
  Version: 4
---

## Summary

Git Commit.Committer Manifest

## Meaning

Committer names the committer recorded in the commit.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5431
import Anechoic.Atoms.AN_S_5542
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5824
namespace «Graph/Node//Artifact//Git Artifact//Git Commit»

def committer : PropertyManifest where
  property := ⟨"Committer"⟩
  subject := .owned (.node git_commit.ref)
  after := some ⟨some git_commit.ref, ["Author"]⟩
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//Git Artifact//Git Commit»
```
