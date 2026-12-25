---
Atom Family: SPEC
Atom ID: AN-S-5580
Concern:
  Subject: ID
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
  - AN-S-5580@5
  - AN-S-5580@4
  - AN-S-5580@1
  - AN-S-5580@2
  - AN-S-5580@3
State:
  Status: archived
  Version: 6
---

## Summary

GitHub Check Run.ID Manifest

## Meaning

ID is the numeric GitHub identifier for this record.

## Formal Manifest

```lean
import LAYER_1_LEAN_EDSL_C224.model_manifest_anechoic_lean_edsl_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.REALIZATION_C231.node_manifest_github_check_run_model_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Check Run»

def id : PropertyManifest where
  property := ⟨"ID"⟩
  subject := .owned (.node github_check_run.ref)
  cardinality := exactly 1
  value := {
    format := Nat
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some positive_nat
  }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Check Run»

end Anechoic.Model
```
