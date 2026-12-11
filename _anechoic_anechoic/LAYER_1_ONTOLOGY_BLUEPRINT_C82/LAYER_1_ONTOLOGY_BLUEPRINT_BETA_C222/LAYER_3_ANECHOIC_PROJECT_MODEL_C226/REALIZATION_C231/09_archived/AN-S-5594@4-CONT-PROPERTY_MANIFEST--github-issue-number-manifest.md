---
Atom Family: SPEC
Atom ID: AN-S-5594
Concern:
  Subject: Number
  Path: Graph/Node//Artifact//GitHub Artifact//GitHub Issue
  Relation: IS_PROPERTY_OF
Context:
  Template: property_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C231
  IS_REPLACEMENT_FOR:
  - AN-S-5594@1
  - AN-S-5594@2
  - AN-S-5594@3
State:
  Status: archived
  Version: 4
---

## Summary

GitHub Issue.Number Manifest

## Meaning

Number identifies the record within its GitHub repository.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5431
import Anechoic.Atoms.AN_S_5593
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5824
namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Issue»

def number : PropertyManifest where
  property := ⟨"Number"⟩
  subject := .owned (.node github_issue.ref)
  after := some ⟨some github_issue.ref, ["Repository ID"]⟩
  cardinality := exactly 1
  value := {
    format := Nat
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.predicate (fun value => 0 < value) (fun _ => inferInstance))
  }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Issue»
```
