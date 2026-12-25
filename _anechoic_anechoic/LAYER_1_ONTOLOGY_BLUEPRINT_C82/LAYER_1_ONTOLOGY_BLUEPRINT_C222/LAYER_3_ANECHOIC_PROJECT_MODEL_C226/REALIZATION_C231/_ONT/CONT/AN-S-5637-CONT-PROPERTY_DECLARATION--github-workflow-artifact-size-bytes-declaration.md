---
Atom Family: SPEC
Atom ID: AN-S-5637
Concern:
  Subject: Size Bytes
  Path: Graph/Node//Artifact//GitHub Artifact//GitHub Workflow Artifact
  Relation: IS_PROPERTY_OF
Context:
  Template: property_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C231
  IS_REPLACEMENT_FOR:
  - AN-S-5637@6
  - AN-S-5637@5
  - AN-S-5637@4
  - AN-S-5637@1
  - AN-S-5637@2
  - AN-S-5637@3
State:
  Status: active
  Version: 7
---

## Summary

GitHub Workflow Artifact.Size Bytes Declaration

## Meaning

Size Bytes measures the retained asset in bytes.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.REALIZATION_C231.node_declaration_github_workflow_artifact_model_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Workflow Artifact»

def size_bytes : PropertyDeclaration where
  property := ⟨"Size Bytes"⟩
  authority := "SSOT"
  subject := .owned (.node github_workflow_artifact.ref)
  after := some ⟨some github_workflow_artifact.ref, ["Name"]⟩
  cardinality := exactly 1
  value := { format := Nat, cardinality := exactly 1 }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Workflow Artifact»

end Anechoic.Model
```
