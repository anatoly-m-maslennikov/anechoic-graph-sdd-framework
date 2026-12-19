---
Atom Family: SPEC
Atom ID: AN-S-5451
Concern:
  Subject: Endpoint
  Path: Atom.Header.Directive.Ticket.Target
  Relation: IS_PROPERTY_OF
Context:
  Template: property_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5451@8
  - AN-S-5451@7
  - AN-S-5451@6
  - AN-S-5451@5
  - AN-S-5451@4
  - AN-S-5451@1
  - AN-S-5451@2
  - AN-S-5451@3
State:
  Status: active
  Version: 9
---

## Summary

Atom.Header.Context.Ticket.Target.Endpoint Declaration

## Meaning

Endpoint is the ID of the Target API Endpoint.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.property_declaration_atom_header_context_ticket_target_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace Atom.Header.Directive.Ticket.Target

def endpoint : PropertyDeclaration where
  property := ⟨"Endpoint"⟩
  authority := "SSOT"
  subject := .owned (.property Atom.Header.Directive.Ticket.target.ref)
  after := some (Atom.Header.Directive.Ticket.target.ref.child "Component")
  value := {
    format := String
    cardinality := exactly 1
    rule := some (.predicate (fun value =>
      (value.startsWith "EP" && value.length > 2 &&
        (value.drop 2).toString.toList.all Char.isDigit) = true) (fun _ => inferInstance))
  }

end Atom.Header.Directive.Ticket.Target

end Anechoic.Model
```
