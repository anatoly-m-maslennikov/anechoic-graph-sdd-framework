---
Atom Family: SPEC
Atom ID: AN-S-5621
Concern:
  Subject: Published At
  Path: Graph/Node//Artifact//GitHub Artifact//GitHub Release
  Relation: IS_PROPERTY_OF
Context:
  Template: property_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C231
  IS_REPLACEMENT_FOR:
  - AN-S-5621@1
  - AN-S-5621@2
  - AN-S-5621@3
State:
  Status: archived
  Version: 4
---

## Summary

GitHub Release.Published At Manifest

## Meaning

Published At records when publication occurred.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5431
import Anechoic.Atoms.AN_S_5619
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5824
namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Release»

def published_at : PropertyManifest where
  property := ⟨"Published At"⟩
  subject := .owned (.node github_release.ref)
  after := some ⟨some github_release.ref, ["Prerelease"]⟩
  value := {
    format := String
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.predicate (fun value =>
      (Std.Time.ZonedDateTime.fromISO8601String value).isOk = true) (fun _ => inferInstance))
  }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Release»
```
