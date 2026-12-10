---
Atom Family: SPEC
Atom ID: AN-S-5604
Concern:
  Subject: Merged At
  Path: Graph/Node//Artifact//GitHub Artifact//GitHub Pull Request
  Relation: IS_PROPERTY_OF
Context:
  Template: property_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C231
  IS_REPLACEMENT_FOR:
  - AN-S-5604@1
  - AN-S-5604@2
State:
  Status: archived
  Version: 3
---

## Summary

GitHub Pull Request.Merged At Manifest

## Meaning

Merged At records when the pull request was merged.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5431
import Anechoic.Atoms.AN_S_5605
import Anechoic.Atoms.AN_S_5664
import Anechoic.Atoms.AN_S_5686
namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Pull Request»

def merged_at : PropertyManifest where
  property := ⟨"Merged At"⟩
  subject := .owned (.node github_pull_request.ref)
  after := some ⟨some github_pull_request.ref, ["Head Commit ID"]⟩
  value := {
    format := String
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.predicate (fun value =>
      (Std.Time.ZonedDateTime.fromISO8601String value).isOk = true) (fun _ => inferInstance))
  }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Pull Request»
```
