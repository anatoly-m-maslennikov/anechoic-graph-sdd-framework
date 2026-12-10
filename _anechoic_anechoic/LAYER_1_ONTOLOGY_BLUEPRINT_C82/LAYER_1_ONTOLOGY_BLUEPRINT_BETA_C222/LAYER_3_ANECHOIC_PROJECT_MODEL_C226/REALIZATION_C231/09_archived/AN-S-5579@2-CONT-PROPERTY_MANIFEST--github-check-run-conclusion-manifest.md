---
Atom Family: SPEC
Atom ID: AN-S-5579
Concern:
  Subject: Conclusion
  Path: Graph/Node//Artifact//GitHub Artifact//GitHub Check Run
  Relation: IS_PROPERTY_OF
Context:
  Template: property_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C231
  IS_REPLACEMENT_FOR:
  - AN-S-5579@1
State:
  Status: archived
  Version: 2
---

## Summary

GitHub Check Run.Conclusion Manifest

## Meaning

Conclusion records the reported outcome when one exists.

## Formal Manifest

```lean
namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Check Run»

def conclusion : PropertyManifest where
  property := ⟨"Conclusion"⟩
  subject := .owned (.node github_check_run.ref)
  after := some ⟨some github_check_run.ref, ["Status"]⟩
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Check Run»
```
