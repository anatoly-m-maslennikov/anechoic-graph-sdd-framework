---
Atom Family: SPEC
Atom ID: AN-S-5601
Concern:
  Subject: Head Commit ID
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
  - AN-S-5601@1
  - AN-S-5601@2
  - AN-S-5601@3
State:
  Status: archived
  Version: 4
---

## Summary

GitHub Pull Request.Head Commit ID Manifest

## Meaning

Head Commit ID identifies the current head commit.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5431
import Anechoic.Atoms.AN_S_5550
import Anechoic.Atoms.AN_S_5605
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5824
namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Pull Request»

def head_commit_id : PropertyManifest where
  property := ⟨"Head Commit ID"⟩
  subject := .owned (.node github_pull_request.ref)
  after := some ⟨some github_pull_request.ref, ["Head Repository ID"]⟩
  cardinality := exactly 1
  value := {
    format := String
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.predicate (fun value => is_git_object_id value = true) (fun _ => inferInstance))
  }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Pull Request»
```
