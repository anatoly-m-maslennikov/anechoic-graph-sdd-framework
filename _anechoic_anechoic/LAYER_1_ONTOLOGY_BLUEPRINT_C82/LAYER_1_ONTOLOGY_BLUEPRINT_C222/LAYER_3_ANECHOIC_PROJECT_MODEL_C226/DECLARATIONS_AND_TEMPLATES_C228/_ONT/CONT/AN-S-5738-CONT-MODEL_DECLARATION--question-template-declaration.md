---
Atom Family: SPEC
Atom ID: AN-S-5738
Context:
  Template: model_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C228
  IS_REPLACEMENT_FOR:
  - AN-S-5738@4
  - AN-S-5738@1
  - AN-S-5738@2
  - AN-S-5738@3
State:
  Status: active
  Version: 5
---

## Summary

Question Template Declaration

## Meaning

A Question asks for information or a ruling.
It stays open until it has an answer or disposition.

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

def question_template : AtomTemplate where
  name := "Question"
  scope := .ticket
  parent := ⟨ticket_issue_parent.source⟩
  token := "question"

def question_template_parent : ModelRelationFact :=
  ⟨question_template.ref.name, is_narrower_than, question_template.parent.name⟩

end Anechoic.Model
```
