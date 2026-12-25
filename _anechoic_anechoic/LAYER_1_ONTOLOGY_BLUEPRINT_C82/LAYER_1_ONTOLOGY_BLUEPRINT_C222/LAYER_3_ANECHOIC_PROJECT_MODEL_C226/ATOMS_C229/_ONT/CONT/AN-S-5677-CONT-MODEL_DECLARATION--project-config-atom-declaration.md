---
Atom Family: SPEC
Atom ID: AN-S-5677
Concern:
  Subject: Project Config
  Path: Atom
  Relation: IS_NARROWER_THAN
Context:
  Template: model_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5677@5
  - AN-S-5677@4
  - AN-S-5677@1
  - AN-S-5677@2
  - AN-S-5677@3
State:
  Status: active
  Version: 6
---

## Summary

Project Config Atom Declaration

## Meaning

Project Config is the configuration family of Atom.
It inherits the Templates declared for it in the compiled Model.
A Template is optional unless the chosen subtype requires it.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_declaration_atom_family_format
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.node_declaration_atom_declaration
import LAYER_2_ANECHOIC_ABSTRACT_MODEL_C225.model_declaration_node_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_declaration_is_narrower_than
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_declaration_relation_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

def project_config_atom_parent : ModelRelationFact :=
  ⟨"Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Project Config", is_narrower_than, atom.ref.name⟩

def project_config_atom_family : AtomFamilyBinding where
  node_ref := ⟨project_config_atom_parent.source⟩
  family := .project_config

end Anechoic.Model
```
