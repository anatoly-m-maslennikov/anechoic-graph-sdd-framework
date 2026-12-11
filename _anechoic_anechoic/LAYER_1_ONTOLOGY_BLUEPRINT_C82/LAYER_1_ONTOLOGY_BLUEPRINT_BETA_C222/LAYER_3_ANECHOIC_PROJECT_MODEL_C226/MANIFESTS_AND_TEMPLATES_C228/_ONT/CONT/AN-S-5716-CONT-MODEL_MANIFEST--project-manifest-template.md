---
Atom Family: SPEC
Atom ID: AN-S-5716
Concern:
  Subject: Project Manifest
  Path: Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification//Manifest//Structure
    Manifest//Component Manifest
  Relation: IS_NARROWER_THAN
Context:
  Template: model_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C228
  IS_REPLACEMENT_FOR:
  - AN-S-5716@4
  - AN-S-5716@1
  - AN-S-5716@2
  - AN-S-5716@3
State:
  Status: active
  Version: 5
---

## Summary

Project Manifest Template

## Meaning

A Project Manifest is a Component Manifest for the Project root.

## Formal Manifest

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_manifest_atom_template_model_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MANIFESTS_AND_TEMPLATES_C228.model_manifest_component_manifest_template_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MANIFESTS_AND_TEMPLATES_C228.model_manifest_template_scope_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_manifest_is_narrower_than
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_manifest_relation_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

def project_manifest_template : AtomTemplate where
  name := "Project Manifest"
  scope := .project
  parent := component_manifest_template.ref
  token := "project_manifest"

def project_manifest_template_parent : ModelRelationFact :=
  ⟨project_manifest_template.ref.name, is_narrower_than, project_manifest_template.parent.name⟩

end Anechoic.Model
```
