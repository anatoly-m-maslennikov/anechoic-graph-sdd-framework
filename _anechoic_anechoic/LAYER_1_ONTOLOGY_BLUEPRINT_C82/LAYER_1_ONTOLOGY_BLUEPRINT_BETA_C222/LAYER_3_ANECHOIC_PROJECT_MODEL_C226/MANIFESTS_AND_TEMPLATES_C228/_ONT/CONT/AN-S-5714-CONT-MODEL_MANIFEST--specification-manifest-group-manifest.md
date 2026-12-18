---
Atom Family: SPEC
Atom ID: AN-S-5714
Context:
  Template: model_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C228
  IS_REPLACEMENT_FOR:
  - AN-S-5714@5
  - AN-S-5714@4
  - AN-S-5714@1
  - AN-S-5714@2
  - AN-S-5714@3
State:
  Status: active
  Version: 6
---

## Summary

Specification Manifest Group Manifest

## Meaning

Structure Manifests define Components and API Endpoints.
Model Manifests define ontology entities and their rules.

Each formal section of a Manifest shall be self-sufficient. The section
shall identify what it declares and explicitly reference the formal
declarations it depends on. Resolve a parent reference by the parent
entity's identifier. The Atom header, filing path, and prose shall
supply no facts required to interpret the formal section.

## Formal Manifest

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_manifest_specification_atom_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_manifest_is_narrower_than
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_manifest_relation_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

def spec_manifest_parent : ModelRelationFact :=
  ⟨spec_atom_parent.source ++ "//Manifest", is_narrower_than, spec_atom_parent.source⟩

def structure_manifest_parent : ModelRelationFact :=
  ⟨spec_manifest_parent.source ++ "//Structure Manifest", is_narrower_than, spec_manifest_parent.source⟩

def model_manifest_parent : ModelRelationFact :=
  ⟨spec_manifest_parent.source ++ "//Model Manifest", is_narrower_than, spec_manifest_parent.source⟩

def entity_manifest_parent : ModelRelationFact :=
  ⟨model_manifest_parent.source ++ "//Entity Manifest", is_narrower_than, model_manifest_parent.source⟩


def property_manifest_template_parent : ModelRelationFact :=
  ⟨entity_manifest_parent.source ++ "//Property Manifest", is_narrower_than, entity_manifest_parent.source⟩

end Anechoic.Model
```
