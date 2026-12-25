---
Atom Family: SPEC
Atom ID: AN-S-5639
Concern:
  Subject: Attempt
  Path: Graph/Node//Artifact//GitHub Artifact//GitHub Workflow Run
  Relation: IS_PROPERTY_OF
Context:
  Template: property_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C231
  IS_REPLACEMENT_FOR:
  - AN-S-5639@1
  - AN-S-5639@2
  - AN-S-5639@3
State:
  Status: archived
  Version: 4
---

## Summary

GitHub Workflow Run.Attempt Manifest

## Meaning

Attempt is the one-based run attempt number.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5431
import Anechoic.Atoms.AN_S_5643
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5824
namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Workflow Run»

def attempt : PropertyManifest where
  property := ⟨"Attempt"⟩
  subject := .owned (.node github_workflow_run.ref)
  after := some ⟨some github_workflow_run.ref, ["Workflow ID"]⟩
  cardinality := exactly 1
  value := {
    format := Nat
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.predicate (fun value => 0 < value) (fun _ => inferInstance))
  }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Workflow Run»
```
