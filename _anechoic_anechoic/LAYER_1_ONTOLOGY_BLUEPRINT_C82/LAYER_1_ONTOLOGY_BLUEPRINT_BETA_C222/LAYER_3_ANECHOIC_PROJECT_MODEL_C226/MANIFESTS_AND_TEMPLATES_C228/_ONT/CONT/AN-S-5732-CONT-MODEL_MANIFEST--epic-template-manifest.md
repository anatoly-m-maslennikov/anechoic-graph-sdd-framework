---
Atom Family: SPEC
Atom ID: AN-S-5732
Context:
  Template: model_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C228
  IS_REPLACEMENT_FOR:
  - AN-S-5732@4
  - AN-S-5732@1
  - AN-S-5732@2
  - AN-S-5732@3
State:
  Status: active
  Version: 5
---

## Summary

Epic Template Manifest

## Meaning

An Epic groups related work.
It shares the Ticket rules inherited by Task.

## Formal Manifest

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_manifest_atom_template_model_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MANIFESTS_AND_TEMPLATES_C228.model_manifest_template_scope_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MANIFESTS_AND_TEMPLATES_C228.model_manifest_task_template_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_manifest_is_narrower_than
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_manifest_relation_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

def epic_template : AtomTemplate where
  name := "Epic"
  scope := .ticket
  parent := task_template.ref
  token := "epic"

def epic_template_parent : ModelRelationFact :=
  ⟨epic_template.ref.name, is_narrower_than, epic_template.parent.name⟩

end Anechoic.Model
```
