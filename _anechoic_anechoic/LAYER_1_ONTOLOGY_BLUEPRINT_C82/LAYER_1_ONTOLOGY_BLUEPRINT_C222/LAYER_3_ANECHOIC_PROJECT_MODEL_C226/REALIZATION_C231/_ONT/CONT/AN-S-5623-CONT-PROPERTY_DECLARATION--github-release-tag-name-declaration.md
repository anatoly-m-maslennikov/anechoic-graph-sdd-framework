---
Atom Family: SPEC
Atom ID: AN-S-5623
Concern:
  Subject: Tag Name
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
  - AN-S-5623@6
  - AN-S-5623@5
  - AN-S-5623@4
  - AN-S-5623@1
  - AN-S-5623@2
  - AN-S-5623@3
State:
  Status: active
  Version: 7
---

## Summary

GitHub Release.Tag Name Declaration

## Meaning

Tag Name names the associated Git tag.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.REALIZATION_C231.node_declaration_github_release_model_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Release»

def tag_name : PropertyDeclaration where
  property := ⟨"Tag Name"⟩
  authority := "SSOT"
  subject := .owned (.node github_release.ref)
  after := some ⟨some github_release.ref, ["Repository ID"]⟩
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1 }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Release»

end Anechoic.Model
```
