---
Atom Family: SPEC
Atom ID: AN-S-5570
Concern:
  Subject: Tag Object ID
  Path: Graph/Node//Artifact//Git Artifact//Git Tag
  Relation: IS_PROPERTY_OF
Context:
  Template: property_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C231
  IS_REPLACEMENT_FOR:
  - AN-S-5570@4
  - AN-S-5570@1
  - AN-S-5570@2
  - AN-S-5570@3
State:
  Status: archived
  Version: 5
---

## Summary

Git Tag.Tag Object ID Manifest

## Meaning

Tag Object ID identifies the annotated tag object when present.

## Formal Manifest

```lean
import LAYER_1_LEAN_EDSL_C224.model_manifest_anechoic_lean_edsl_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.REALIZATION_C231.model_manifest_git_object_id_format_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.REALIZATION_C231.node_manifest_git_tag_model_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace «Graph/Node//Artifact//Git Artifact//Git Tag»

def tag_object_id : PropertyManifest where
  property := ⟨"Tag Object ID"⟩
  subject := .owned (.node git_tag.ref)
  after := some ⟨some git_tag.ref, ["Target Object ID"]⟩
  value := {
    format := String
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.predicate (fun value => is_git_object_id value = true) (fun _ => inferInstance))
  }

end «Graph/Node//Artifact//Git Artifact//Git Tag»

end Anechoic.Model
```
