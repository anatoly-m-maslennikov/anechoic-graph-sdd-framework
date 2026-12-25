---
Atom Family: SPEC
Atom ID: AN-S-5570
Concern:
  Subject: Tag Object ID
  Path: Graph/Node//Artifact//Git Artifact//Git Tag
  Relation: IS_PROPERTY_OF
Context:
  Template: property_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C231
  IS_REPLACEMENT_FOR:
  - AN-S-5570@6
  - AN-S-5570@5
  - AN-S-5570@4
  - AN-S-5570@1
  - AN-S-5570@2
  - AN-S-5570@3
State:
  Status: active
  Version: 7
---

## Summary

Git Tag.Tag Object ID Declaration

## Meaning

Tag Object ID identifies the annotated tag object when present.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.REALIZATION_C231.model_declaration_git_object_id_format_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.REALIZATION_C231.node_declaration_git_tag_model_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace «Graph/Node//Artifact//Git Artifact//Git Tag»

def tag_object_id : PropertyDeclaration where
  property := ⟨"Tag Object ID"⟩
  authority := "SSOT"
  subject := .owned (.node git_tag.ref)
  after := some ⟨some git_tag.ref, ["Target Object ID"]⟩
  value := {
    format := String
    cardinality := exactly 1
    rule := some (.predicate (fun value => is_git_object_id value = true) (fun _ => inferInstance))
  }

end «Graph/Node//Artifact//Git Artifact//Git Tag»

end Anechoic.Model
```
