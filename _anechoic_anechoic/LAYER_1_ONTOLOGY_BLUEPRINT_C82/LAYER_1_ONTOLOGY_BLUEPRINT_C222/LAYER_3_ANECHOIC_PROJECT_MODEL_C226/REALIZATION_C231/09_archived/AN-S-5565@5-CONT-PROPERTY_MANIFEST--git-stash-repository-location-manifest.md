---
Atom Family: SPEC
Atom ID: AN-S-5565
Concern:
  Subject: Repository Location
  Path: Graph/Node//Artifact//Git Artifact//Git Stash
  Relation: IS_PROPERTY_OF
Context:
  Template: property_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C231
  IS_REPLACEMENT_FOR:
  - AN-S-5565@4
  - AN-S-5565@1
  - AN-S-5565@2
  - AN-S-5565@3
State:
  Status: archived
  Version: 5
---

## Summary

Git Stash.Repository Location Manifest

## Meaning

Repository Location identifies the relevant local repository or remote address.

## Formal Manifest

```lean
import LAYER_1_LEAN_EDSL_C224.model_manifest_anechoic_lean_edsl_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.REALIZATION_C231.node_manifest_git_stash_model_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace «Graph/Node//Artifact//Git Artifact//Git Stash»

def repository_location : PropertyManifest where
  property := ⟨"Repository Location"⟩
  subject := .owned (.node git_stash.ref)
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//Git Artifact//Git Stash»

end Anechoic.Model
```
