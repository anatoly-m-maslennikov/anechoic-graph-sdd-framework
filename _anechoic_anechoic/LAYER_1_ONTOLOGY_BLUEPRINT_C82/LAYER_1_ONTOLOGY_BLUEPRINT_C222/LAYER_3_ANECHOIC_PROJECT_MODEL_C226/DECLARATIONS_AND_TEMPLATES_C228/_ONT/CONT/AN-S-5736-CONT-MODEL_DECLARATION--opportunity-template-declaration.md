---
Atom Family: SPEC
Atom ID: AN-S-5736
Context:
  Template: model_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C228
  IS_REPLACEMENT_FOR:
  - AN-S-5736@4
  - AN-S-5736@1
  - AN-S-5736@2
  - AN-S-5736@3
State:
  Status: active
  Version: 5
---

## Summary

Opportunity Template Declaration

## Meaning

An Opportunity records a possible improvement.
Its value can be evaluated before work is planned.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_declaration_atom_template_model_declaration
import LAYER_2_ANECHOIC_ABSTRACT_MODEL_C225.model_declaration_node_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.DECLARATIONS_AND_TEMPLATES_C228.model_declaration_template_scope_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_declaration_ticket_issue_group_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_declaration_is_narrower_than
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_declaration_relation_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

def opportunity_template : AtomTemplate where
  name := "Opportunity"
  scope := .ticket
  parent := ⟨ticket_issue_parent.source⟩
  token := "opportunity"
  aliases := ["Opportunity"]

def opportunity_template_parent : ModelRelationFact :=
  ⟨opportunity_template.ref.name, is_narrower_than, opportunity_template.parent.name⟩

end Anechoic.Model
```
