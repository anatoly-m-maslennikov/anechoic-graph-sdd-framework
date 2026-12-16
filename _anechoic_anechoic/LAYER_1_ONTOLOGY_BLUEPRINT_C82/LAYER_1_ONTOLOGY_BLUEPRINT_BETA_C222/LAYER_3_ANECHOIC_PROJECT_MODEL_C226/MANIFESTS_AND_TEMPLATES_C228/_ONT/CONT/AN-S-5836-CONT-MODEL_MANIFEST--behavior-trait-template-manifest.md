---
Atom Family: SPEC
Atom ID: AN-S-5836
Concern:
  Subject: Behavior Trait
  Path: Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification
  Relation: IS_NARROWER_THAN
Context:
  Template: model_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C228
  IS_REPLACEMENT_FOR:
  - AN-S-5836@2
  - AN-S-5836@1
State:
  Status: active
  Version: 3
---

## Summary

Behavior Trait Template Manifest

## Meaning

A Behavior Trait states required or forbidden behavior.
Its Component and descendants can adopt it explicitly in a Boundary, Contract, or Solution.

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

def behavior_trait_template : AtomTemplate where
  name := "Behavior Trait"
  scope := .project
  parent := spec_atom_family.node_ref
  token := "behavior_trait"

def behavior_trait_template_parent : ModelRelationFact :=
  ⟨behavior_trait_template.ref.name, is_narrower_than, behavior_trait_template.parent.name⟩

end Anechoic.Model
```
