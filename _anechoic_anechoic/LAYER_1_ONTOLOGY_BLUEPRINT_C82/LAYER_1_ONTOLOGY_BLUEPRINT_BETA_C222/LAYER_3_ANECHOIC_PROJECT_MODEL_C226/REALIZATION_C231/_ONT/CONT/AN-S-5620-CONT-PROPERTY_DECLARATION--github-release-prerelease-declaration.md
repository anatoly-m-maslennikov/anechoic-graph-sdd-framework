---
Atom Family: SPEC
Atom ID: AN-S-5620
Concern:
  Subject: Prerelease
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
  - AN-S-5620@6
  - AN-S-5620@5
  - AN-S-5620@4
  - AN-S-5620@1
  - AN-S-5620@2
  - AN-S-5620@3
State:
  Status: active
  Version: 7
---

## Summary

GitHub Release.Prerelease Declaration

## Meaning

Prerelease records whether this publication is marked as a pre-release.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.REALIZATION_C231.node_declaration_github_release_model_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Release»

def prerelease : PropertyDeclaration where
  property := ⟨"Prerelease"⟩
  authority := "SSOT"
  subject := .owned (.node github_release.ref)
  after := some ⟨some github_release.ref, ["Draft"]⟩
  cardinality := exactly 1
  value := { format := Bool, cardinality := exactly 1 }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Release»

end Anechoic.Model
```
