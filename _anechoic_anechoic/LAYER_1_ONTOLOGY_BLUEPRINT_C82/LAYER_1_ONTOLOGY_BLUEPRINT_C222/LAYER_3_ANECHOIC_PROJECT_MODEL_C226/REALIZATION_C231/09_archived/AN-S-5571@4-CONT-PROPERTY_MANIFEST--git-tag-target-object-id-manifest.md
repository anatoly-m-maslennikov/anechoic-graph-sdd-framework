---
Atom Family: SPEC
Atom ID: AN-S-5571
Concern:
  Subject: Target Object ID
  Path: Graph/Node//Artifact//Git Artifact//Git Tag
  Relation: IS_PROPERTY_OF
Context:
  Template: property_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C231
  IS_REPLACEMENT_FOR:
  - AN-S-5571@1
  - AN-S-5571@2
  - AN-S-5571@3
State:
  Status: archived
  Version: 4
---

## Summary

Git Tag.Target Object ID Manifest

## Meaning

Target Object ID identifies the object explicitly tagged.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5431
import Anechoic.Atoms.AN_S_5550
import Anechoic.Atoms.AN_S_5567
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5824
namespace «Graph/Node//Artifact//Git Artifact//Git Tag»

def target_object_id : PropertyManifest where
  property := ⟨"Target Object ID"⟩
  subject := .owned (.node git_tag.ref)
  after := some ⟨some git_tag.ref, ["Ref Name"]⟩
  cardinality := exactly 1
  value := {
    format := String
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.predicate (fun value => is_git_object_id value = true) (fun _ => inferInstance))
  }

end «Graph/Node//Artifact//Git Artifact//Git Tag»
```
