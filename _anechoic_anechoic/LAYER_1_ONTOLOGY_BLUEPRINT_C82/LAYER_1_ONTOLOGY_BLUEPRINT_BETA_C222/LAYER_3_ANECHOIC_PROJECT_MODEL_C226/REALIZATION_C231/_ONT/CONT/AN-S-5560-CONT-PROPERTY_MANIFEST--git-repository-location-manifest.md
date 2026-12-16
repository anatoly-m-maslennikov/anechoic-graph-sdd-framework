---
Atom Family: SPEC
Atom ID: AN-S-5560
Concern:
  Subject: Location
  Path: Graph/Node//Artifact//Git Artifact//Git Repository
  Relation: IS_PROPERTY_OF
Context:
  Template: property_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C231
  IS_REPLACEMENT_FOR:
  - AN-S-5560@6
  - AN-S-5560@5
  - AN-S-5560@4
  - AN-S-5560@1
  - AN-S-5560@2
  - AN-S-5560@3
State:
  Status: active
  Version: 7
---

## Summary

Git Repository.Location Manifest

## Meaning

Location identifies this repository by local location or remote address.

## Formal Manifest

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.REALIZATION_C231.node_manifest_git_repository_model_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace «Graph/Node//Artifact//Git Artifact//Git Repository»

def location : PropertyManifest where
  property := ⟨"Location"⟩
  authority := "SSOT"
  subject := .owned (.node git_repository.ref)
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1 }

end «Graph/Node//Artifact//Git Artifact//Git Repository»

end Anechoic.Model
```
