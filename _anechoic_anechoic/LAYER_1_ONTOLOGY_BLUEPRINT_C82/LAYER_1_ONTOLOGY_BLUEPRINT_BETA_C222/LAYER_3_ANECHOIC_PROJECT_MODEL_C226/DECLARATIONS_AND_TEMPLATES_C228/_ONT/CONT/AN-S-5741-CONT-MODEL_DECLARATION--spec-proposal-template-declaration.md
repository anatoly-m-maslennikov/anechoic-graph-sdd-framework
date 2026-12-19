---
Atom Family: SPEC
Atom ID: AN-S-5741
Concern:
  Subject: Spec Proposal
  Path: Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Ticket//Asset
  Relation: IS_NARROWER_THAN
Context:
  Template: model_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C228
  IS_REPLACEMENT_FOR:
  - AN-S-5741@4
  - AN-S-5741@1
  - AN-S-5741@2
  - AN-S-5741@3
State:
  Status: active
  Version: 5
---

## Summary

Spec Proposal Template Declaration

## Meaning

A Spec Proposal records the scope, proposal, and details of a proposed change.
It belongs to the Ticket Asset group.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_declaration_atom_template_model_declaration
import LAYER_2_ANECHOIC_ABSTRACT_MODEL_C225.model_declaration_node_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.DECLARATIONS_AND_TEMPLATES_C228.model_declaration_template_scope_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_declaration_ticket_asset_group_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_declaration_is_narrower_than
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_declaration_relation_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

def spec_proposal_template : AtomTemplate where
  name := "Spec Proposal"
  scope := .ticket
  parent := ⟨ticket_asset_parent.source⟩
  token := "spec_proposal"

def spec_proposal_template_parent : ModelRelationFact :=
  ⟨spec_proposal_template.ref.name, is_narrower_than, spec_proposal_template.parent.name⟩

end Anechoic.Model
```
