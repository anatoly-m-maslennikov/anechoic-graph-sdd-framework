---
Atom Family: SPEC
Atom ID: AN-S-5535
Concern:
  Subject: Ref Name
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
  - AN-S-5535@1
  - AN-S-5535@2
  - AN-S-5535@3
State:
  Status: archived
  Version: 4
---

## Summary

Git Branch.Ref Name Manifest

## Meaning

Ref Name is the full name of the Branch ref.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5431
import Anechoic.Atoms.AN_S_5534
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5824
namespace «Graph/Node//Artifact//Git Artifact//Git Branch»

def ref_name : PropertyManifest where
  property := ⟨"Ref Name"⟩
  subject := .owned (.node git_branch.ref)
  after := some ⟨some git_branch.ref, ["Repository Location"]⟩
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//Git Artifact//Git Branch»
```
