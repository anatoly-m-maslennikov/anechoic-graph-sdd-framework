---
Atom Family: SPEC
Atom ID: AN-S-5731
Context:
  Template: model_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C228
  IS_REPLACEMENT_FOR:
  - AN-S-5731@4
  - AN-S-5731@1
  - AN-S-5731@2
  - AN-S-5731@3
State:
  Status: active
  Version: 5
---

## Summary

Bug Template Manifest

## Meaning

A Bug records a defect against expected behavior.
It identifies what needs correction.

## Formal Manifest

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_manifest_atom_template_model_manifest
import LAYER_2_ANECHOIC_ABSTRACT_MODEL_C225.model_manifest_node_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MANIFESTS_AND_TEMPLATES_C228.model_manifest_template_scope_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_manifest_ticket_issue_group_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_manifest_is_narrower_than
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_manifest_relation_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

def bug_template : AtomTemplate where
  name := "Bug"
  scope := .ticket
  parent := ⟨ticket_issue_parent.source⟩
  token := "bug"

def bug_template_parent : ModelRelationFact :=
  ⟨bug_template.ref.name, is_narrower_than, bug_template.parent.name⟩

end Anechoic.Model
```
