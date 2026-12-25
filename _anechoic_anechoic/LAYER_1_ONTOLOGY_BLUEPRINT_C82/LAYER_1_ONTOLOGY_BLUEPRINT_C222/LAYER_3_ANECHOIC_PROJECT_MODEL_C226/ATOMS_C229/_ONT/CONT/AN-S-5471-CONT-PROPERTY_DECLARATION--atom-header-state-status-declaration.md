---
Atom Family: SPEC
Atom ID: AN-S-5471
Concern:
  Subject: Status
  Path: Atom.Header.State
  Relation: IS_PROPERTY_OF
Context:
  Template: property_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5471@8
  - AN-S-5471@7
  - AN-S-5471@6
  - AN-S-5471@5
  - AN-S-5471@4
  - AN-S-5471@1
  - AN-S-5471@2
  - AN-S-5471@3
State:
  Status: active
  Version: 9
---

## Summary

Atom.Header.State.Status Declaration

## Meaning

Status records the Atom's lifecycle state. The family Status Declarations
define the closed set of values and their groups.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.property_declaration_atom_header_state_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_declaration_base_status_values_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_declaration_project_config_status_values_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_declaration_specification_status_values_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_declaration_status_group_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_declaration_ticket_status_values_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace Atom.Header.Revision

def status : PropertyDeclaration where
  property := ⟨"status"⟩
  authority := "SSOT"
  subject := .owned (.property Atom.Header.revision.ref)
  cardinality := exactly 1
  value := {
    format := String
    cardinality := exactly 1
    rule := some (.closed_list ((base_atom_status_groups ++ specification_status_groups ++
      project_config_status_groups ++ ticket_status_groups).map Prod.fst).eraseDups) }

end Atom.Header.Revision

end Anechoic.Model
```
