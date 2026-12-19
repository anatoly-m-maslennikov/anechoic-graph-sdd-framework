---
Atom Family: SPEC
Atom ID: AN-S-5614
Concern:
  Subject: Release ID
  Path: Graph/Node//Artifact//GitHub Artifact//GitHub Release Asset
  Relation: IS_PROPERTY_OF
Context:
  Template: property_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C231
  IS_REPLACEMENT_FOR:
  - AN-S-5614@7
  - AN-S-5614@6
  - AN-S-5614@5
  - AN-S-5614@4
  - AN-S-5614@1
  - AN-S-5614@2
  - AN-S-5614@3
State:
  Status: active
  Version: 8
---

## Summary

GitHub Release Asset.Release ID Declaration

## Meaning

Release ID identifies the Release that owns the asset.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.REALIZATION_C231.node_declaration_github_release_asset_model_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Release Asset»

def release_id : PropertyDeclaration where
  property := ⟨"Release ID"⟩
  authority := "SSOT"
  subject := .owned (.node github_release_asset.ref)
  after := some ⟨some github_release_asset.ref, ["Repository ID"]⟩
  cardinality := exactly 1
  value := {
    format := Nat
    cardinality := exactly 1
    rule := some positive_nat
  }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Release Asset»

end Anechoic.Model
```
