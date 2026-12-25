---
Atom Family: SPEC
Atom ID: AN-S-5621
Concern:
  Subject: Published At
  Path: Graph/Node//Artifact//GitHub Artifact//GitHub Release
  Relation: IS_PROPERTY_OF
Context:
  Template: property_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C231
  IS_REPLACEMENT_FOR:
  - AN-S-5621@7
  - AN-S-5621@6
  - AN-S-5621@5
  - AN-S-5621@4
  - AN-S-5621@1
  - AN-S-5621@2
  - AN-S-5621@3
State:
  Status: active
  Version: 8
---

## Summary

GitHub Release.Published At Declaration

## Meaning

Published At records when publication occurred.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.REALIZATION_C231.node_declaration_github_release_model_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Release»

def published_at : PropertyDeclaration where
  property := ⟨"Published At"⟩
  authority := "SSOT"
  subject := .owned (.node github_release.ref)
  after := some ⟨some github_release.ref, ["Prerelease"]⟩
  value := {
    format := String
    cardinality := exactly 1
    rule := some zoned_iso8601
  }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Release»

end Anechoic.Model
```
