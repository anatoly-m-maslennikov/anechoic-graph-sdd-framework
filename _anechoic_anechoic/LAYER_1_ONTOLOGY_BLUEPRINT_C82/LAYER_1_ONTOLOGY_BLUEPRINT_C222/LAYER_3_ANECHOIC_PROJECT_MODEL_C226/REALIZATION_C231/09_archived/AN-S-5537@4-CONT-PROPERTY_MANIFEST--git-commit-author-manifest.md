---
Atom Family: SPEC
Atom ID: AN-S-5537
Concern:
  Subject: Author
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
  - AN-S-5537@1
  - AN-S-5537@2
  - AN-S-5537@3
State:
  Status: archived
  Version: 4
---

## Summary

Git Commit.Author Manifest

## Meaning

Author names the author recorded in the commit.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5431
import Anechoic.Atoms.AN_S_5542
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5824
namespace «Graph/Node//Artifact//Git Artifact//Git Commit»

def author : PropertyManifest where
  property := ⟨"Author"⟩
  subject := .owned (.node git_commit.ref)
  after := some ⟨some git_commit.ref, ["Parent IDs"]⟩
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//Git Artifact//Git Commit»
```
