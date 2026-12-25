---
Atom Family: SPEC
Atom ID: AN-S-5661
Concern:
  Subject: Language
  Path: Graph/Node//Artifact//SSOT//Realization/Content Artifacts/Module
  Relation: IS_PROPERTY_OF
Context:
  Template: property_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C231
  IS_REPLACEMENT_FOR:
  - AN-S-5661@6
  - AN-S-5661@5
  - AN-S-5661@4
  - AN-S-5661@1
  - AN-S-5661@2
  - AN-S-5661@3
State:
  Status: active
  Version: 7
---

## Summary

Language Property Declaration

## Meaning

Language identifies the source language of a Module.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.REALIZATION_C231.node_declaration_module_model_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace «Graph/Node//Artifact//SSOT//Realization/Content Artifacts/Module»

def language : PropertyDeclaration where
  property := ⟨"Language"⟩
  authority := "SSOT"
  subject := .owned (.node module_node.ref)
  value := { format := String, cardinality := exactly 1 }

end «Graph/Node//Artifact//SSOT//Realization/Content Artifacts/Module»

end Anechoic.Model
```
