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
  - AN-S-5540@4
  - AN-S-5540@1
  - AN-S-5540@2
  - AN-S-5540@3
State:
  Status: archived
  Version: 5
---

## Summary

Git Commit.Committer Manifest

## Meaning

Committer names the committer recorded in the commit.

## Formal Manifest

```lean
import LAYER_1_LEAN_EDSL_C224.model_manifest_anechoic_lean_edsl_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.REALIZATION_C231.node_manifest_git_commit_model_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace «Graph/Node//Artifact//Git Artifact//Git Commit»

def committer : PropertyManifest where
  property := ⟨"Committer"⟩
  subject := .owned (.node git_commit.ref)
  after := some ⟨some git_commit.ref, ["Author"]⟩
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//Git Artifact//Git Commit»

end Anechoic.Model
```
