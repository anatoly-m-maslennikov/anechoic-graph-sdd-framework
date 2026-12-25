---
Atom Family: SPEC
Atom ID: AN-S-5473
Concern:
  Subject: Atom
  Path: Graph/Node
  Relation: IS_NARROWER_THAN
Context:
  Template: node_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5473@8
  - AN-S-5473@7
  - AN-S-5473@6
  - AN-S-5473@5
  - AN-S-5473@4
  - AN-S-5473@1
  - AN-S-5473@2
  - AN-S-5473@3
State:
  Status: active
  Version: 9
---

## Summary

Atom Declaration

## Meaning

Header and Content are the two root Properties.
The Atom takes its identity from Header.Identity.ID.

## Formal Declaration

```lean
import LAYER_2_ANECHOIC_ABSTRACT_MODEL_C225.model_declaration_node_declaration
import LAYER_2_ANECHOIC_ABSTRACT_MODEL_C225.model_declaration_property_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_declaration_is_narrower_than
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_declaration_relation_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

def atom : Node where
  ref := ⟨"Atom"⟩
  properties := ["Header", "Content"]
  authority := "SSOT"

def atom_parent : ModelRelationFact :=
  ⟨atom.ref.name, is_narrower_than, node_parent.source⟩

def atom_identity : PropertyRef :=
  ⟨some atom.ref, ["Header", "Identity", "ID"]⟩

end Anechoic.Model
```
