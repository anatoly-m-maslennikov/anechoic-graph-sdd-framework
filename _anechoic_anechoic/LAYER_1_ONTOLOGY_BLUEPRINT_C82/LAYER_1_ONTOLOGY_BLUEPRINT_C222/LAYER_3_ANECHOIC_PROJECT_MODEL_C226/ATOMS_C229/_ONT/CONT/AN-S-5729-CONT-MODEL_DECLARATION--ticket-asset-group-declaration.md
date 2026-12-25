---
Atom Family: SPEC
Atom ID: AN-S-5729
Concern:
  Subject: Asset
  Path: Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Ticket
  Relation: IS_NARROWER_THAN
Context:
  Template: model_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5729@4
  - AN-S-5729@1
  - AN-S-5729@2
  - AN-S-5729@3
State:
  Status: active
  Version: 5
---

## Summary

Ticket Asset Group Declaration

## Meaning

An Asset belongs to the Ticket family. Its Template describes a work report, analysis report, or proposal.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_declaration_ticket_atom_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_declaration_is_narrower_than
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_declaration_relation_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

def ticket_asset_parent : ModelRelationFact :=
  ⟨ticket_atom_parent.source ++ "//Asset", is_narrower_than, ticket_atom_parent.source⟩

end Anechoic.Model
```
