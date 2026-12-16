---
Atom Family: SPEC
Atom ID: AN-S-5715
Concern:
  Subject: Policy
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
  - AN-S-5715@5
  - AN-S-5715@4
  - AN-S-5715@1
  - AN-S-5715@2
  - AN-S-5715@3
State:
  Status: active
  Version: 6
---

## Summary

Policy Template Manifest

## Meaning

A Policy states a rule for its declared scope.
Its stored Template value is policy.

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

def policy_template : AtomTemplate where
  name := "Policy"
  scope := .project
  parent := spec_atom_family.node_ref
  token := "policy"

def policy_template_parent : ModelRelationFact :=
  ⟨policy_template.ref.name, is_narrower_than, policy_template.parent.name⟩

end Anechoic.Model
```
