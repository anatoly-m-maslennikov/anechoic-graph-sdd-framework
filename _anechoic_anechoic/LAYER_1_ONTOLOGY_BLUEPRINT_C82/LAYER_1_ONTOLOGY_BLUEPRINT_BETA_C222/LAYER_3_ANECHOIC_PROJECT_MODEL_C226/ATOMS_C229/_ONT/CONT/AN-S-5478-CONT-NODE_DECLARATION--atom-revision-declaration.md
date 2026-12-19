---
Atom Family: SPEC
Atom ID: AN-S-5478
Concern:
  Subject: Atom Revision
  Path: Atom
  Relation: IS_NARROWER_THAN
Context:
  Template: node_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5478@4
  - AN-S-5478@1
  - AN-S-5478@2
  - AN-S-5478@3
State:
  Status: active
  Version: 5
---

## Summary

Atom Revision Declaration

## Meaning

An Atom Revision is one version of an Atom.
It uses the Atom’s Properties.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.node_declaration_atom_declaration
import LAYER_2_ANECHOIC_ABSTRACT_MODEL_C225.model_declaration_node_declaration
import LAYER_2_ANECHOIC_ABSTRACT_MODEL_C225.model_declaration_property_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_declaration_is_narrower_than
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_declaration_relation_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

def atom_revision : Node where
  ref := ⟨atom.ref.name ++ "//Atom Revision"⟩
  properties := []
  authority := "SSOT"

def atom_revision_parent : ModelRelationFact :=
  ⟨atom_revision.ref.name, is_narrower_than, atom.ref.name⟩

end Anechoic.Model
```
