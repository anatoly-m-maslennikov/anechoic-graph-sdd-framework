---
Atom Family: SPEC
Atom ID: AN-S-5449
Concern:
  Subject: Priority
  Path: Atom.Header.Directive.Ticket
  Relation: IS_PROPERTY_OF
Context:
  Template: property_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5449@8
  - AN-S-5449@7
  - AN-S-5449@6
  - AN-S-5449@5
  - AN-S-5449@4
  - AN-S-5449@1
  - AN-S-5449@2
  - AN-S-5449@3
State:
  Status: active
  Version: 9
---

## Summary

Atom.Header.Context.Ticket.Priority Declaration

## Meaning

A Ticket can declare one integer Priority.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.property_declaration_atom_header_context_ticket_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace Atom.Header.Directive.Ticket

def priority : PropertyDeclaration where
  property := ⟨"Priority"⟩
  authority := "SSOT"
  subject := .owned (.property Atom.Header.Directive.ticket.ref)
  after := some (Atom.Header.Directive.ticket.ref.child "Label")
  value := { format := Int, cardinality := exactly 1 }

end Atom.Header.Directive.Ticket

end Anechoic.Model
```
