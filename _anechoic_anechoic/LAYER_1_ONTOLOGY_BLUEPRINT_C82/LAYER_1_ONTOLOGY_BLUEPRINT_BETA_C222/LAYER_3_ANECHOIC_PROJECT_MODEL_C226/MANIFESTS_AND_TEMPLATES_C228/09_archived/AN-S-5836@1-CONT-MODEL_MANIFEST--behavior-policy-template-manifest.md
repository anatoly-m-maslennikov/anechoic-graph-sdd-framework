---
Atom Family: SPEC
Atom ID: AN-S-5836
Concern:
  Subject: Behavior Policy
  Path: Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification
  Relation: IS_NARROWER_THAN
Context:
  Template: model_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C228
State:
  Status: archived
  Version: 1
---

## Summary

Behavior Policy Template Manifest

## Meaning

A Behavior Policy states required or forbidden behavior.
A formal Boundary, Contract, or Solution can reference it.

## Formal Manifest

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_manifest_atom_family_format
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_manifest_atom_template_model_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_manifest_specification_atom_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MANIFESTS_AND_TEMPLATES_C228.model_manifest_template_scope_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_manifest_is_narrower_than
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_manifest_relation_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

def behavior_policy_template : AtomTemplate where
  name := "Behavior Policy"
  scope := .project
  parent := spec_atom_family.1
  token := "behavior_policy"

def behavior_policy_template_parent : ModelRelationFact :=
  ⟨behavior_policy_template.ref.name, is_narrower_than, behavior_policy_template.parent.name⟩

end Anechoic.Model
```
