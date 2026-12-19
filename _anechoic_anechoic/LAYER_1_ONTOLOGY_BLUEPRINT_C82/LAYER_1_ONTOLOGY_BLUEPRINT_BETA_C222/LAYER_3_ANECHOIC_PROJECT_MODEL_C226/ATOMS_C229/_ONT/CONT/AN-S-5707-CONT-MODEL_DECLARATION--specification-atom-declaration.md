---
Atom Family: SPEC
Atom ID: AN-S-5707
Concern:
  Subject: Specification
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
  - AN-S-5707@5
  - AN-S-5707@4
  - AN-S-5707@1
  - AN-S-5707@2
  - AN-S-5707@3
State:
  Status: active
  Version: 6
---

## Summary

Specification Atom Declaration

## Meaning

A Specification is the Spec family of Atom.
Its family value selects Spec status rules.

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

def spec_atom_parent : ModelRelationFact :=
  ⟨"Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification", is_narrower_than, atom.ref.name⟩

def spec_atom_family : AtomFamilyBinding where
  node_ref := ⟨spec_atom_parent.source⟩
  family := .spec

end Anechoic.Model
```
