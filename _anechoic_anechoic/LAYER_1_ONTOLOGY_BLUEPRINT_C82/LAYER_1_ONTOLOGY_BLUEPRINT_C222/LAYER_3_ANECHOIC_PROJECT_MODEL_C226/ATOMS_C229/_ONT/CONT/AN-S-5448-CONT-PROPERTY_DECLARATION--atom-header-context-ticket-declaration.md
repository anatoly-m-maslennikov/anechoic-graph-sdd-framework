---
Atom Family: SPEC
Atom ID: AN-S-5448
Concern:
  Subject: Ticket
  Path: Atom.Header.Directive
  Relation: IS_PROPERTY_OF
Context:
  Template: property_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5448@8
  - AN-S-5448@7
  - AN-S-5448@6
  - AN-S-5448@5
  - AN-S-5448@4
  - AN-S-5448@1
  - AN-S-5448@2
  - AN-S-5448@3
State:
  Status: active
  Version: 9
---

## Summary

Atom.Header.Context.Ticket Declaration

## Meaning

Ticket groups Context Properties for that role.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.property_declaration_atom_header_context_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace Atom.Header.Directive

def ticket : PropertyDeclaration where
  property := ⟨"Ticket"⟩
  authority := "SSOT"
  subject := .owned (.property Atom.Header.directive.ref)
  after := some (Atom.Header.directive.ref.child "Specification")
  value := { cardinality := exactly 0 }

end Atom.Header.Directive

end Anechoic.Model
```
