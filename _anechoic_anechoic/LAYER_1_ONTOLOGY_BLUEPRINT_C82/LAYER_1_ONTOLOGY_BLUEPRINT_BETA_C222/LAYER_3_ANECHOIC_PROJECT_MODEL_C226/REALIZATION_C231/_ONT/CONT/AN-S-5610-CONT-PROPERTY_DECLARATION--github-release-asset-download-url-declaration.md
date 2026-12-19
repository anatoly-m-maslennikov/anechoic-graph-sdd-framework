---
Atom Family: SPEC
Atom ID: AN-S-5610
Concern:
  Subject: Download URL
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
  - AN-S-5610@6
  - AN-S-5610@5
  - AN-S-5610@4
  - AN-S-5610@1
  - AN-S-5610@2
  - AN-S-5610@3
State:
  Status: active
  Version: 7
---

## Summary

GitHub Release Asset.Download URL Declaration

## Meaning

Download URL is the asset's reported download address.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.REALIZATION_C231.node_declaration_github_release_asset_model_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Release Asset»

def download_url : PropertyDeclaration where
  property := ⟨"Download URL"⟩
  authority := "SSOT"
  subject := .owned (.node github_release_asset.ref)
  after := some ⟨some github_release_asset.ref, ["Size Bytes"]⟩
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1 }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Release Asset»

end Anechoic.Model
```
