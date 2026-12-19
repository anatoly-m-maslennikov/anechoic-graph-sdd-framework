---
Atom Family: SPEC
Atom ID: AN-S-5730
Concern:
  Subject: Ticket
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
  - AN-S-5730@5
  - AN-S-5730@4
  - AN-S-5730@1
  - AN-S-5730@2
  - AN-S-5730@3
State:
  Status: active
  Version: 6
---

## Summary

Ticket Atom Declaration

## Meaning

A Ticket is the Ticket family of Atom.
Its family value selects Ticket status rules.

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

def ticket_atom_parent : ModelRelationFact :=
  ⟨"Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Ticket", is_narrower_than, atom.ref.name⟩

def ticket_atom_family : AtomFamilyBinding where
  node_ref := ⟨ticket_atom_parent.source⟩
  family := .ticket

end Anechoic.Model
```
