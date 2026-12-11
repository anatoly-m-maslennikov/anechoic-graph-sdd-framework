---
Atom Family: SPEC
Atom ID: AN-S-5737
Context:
  Template: model_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C228
  IS_REPLACEMENT_FOR:
  - AN-S-5737@4
  - AN-S-5737@1
  - AN-S-5737@2
  - AN-S-5737@3
State:
  Status: active
  Version: 5
---

## Summary

Problem Template Manifest

## Meaning

A Problem records an undesirable condition.
It may need investigation to find its cause.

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

def problem_template : AtomTemplate where
  name := "Problem"
  scope := .ticket
  parent := ⟨ticket_issue_parent.source⟩
  token := "problem"
  aliases := ["PROBLEM"]

def problem_template_parent : ModelRelationFact :=
  ⟨problem_template.ref.name, is_narrower_than, problem_template.parent.name⟩

end Anechoic.Model
```
