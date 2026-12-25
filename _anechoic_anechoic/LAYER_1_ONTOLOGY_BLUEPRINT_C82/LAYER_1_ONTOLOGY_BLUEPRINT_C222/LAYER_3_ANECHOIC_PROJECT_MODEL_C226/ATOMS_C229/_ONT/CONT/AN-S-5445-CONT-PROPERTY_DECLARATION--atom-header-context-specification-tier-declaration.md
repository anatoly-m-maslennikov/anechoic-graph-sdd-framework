---
Atom Family: SPEC
Atom ID: AN-S-5445
Concern:
  Subject: Tier
  Path: Atom.Header.Directive.Specification
  Relation: IS_PROPERTY_OF
Context:
  Template: property_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5445@8
  - AN-S-5445@7
  - AN-S-5445@6
  - AN-S-5445@5
  - AN-S-5445@4
  - AN-S-5445@1
  - AN-S-5445@2
  - AN-S-5445@3
State:
  Status: active
  Version: 9
---

## Summary

Atom.Header.Context.Specification.Tier Declaration

## Meaning

Tier is an integer on a Specification. The Template can narrow its values.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.property_declaration_atom_header_context_specification_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace Atom.Header.Directive.Specification

def tier : PropertyDeclaration where
  property := ⟨"Tier"⟩
  authority := "SSOT"
  subject := .owned (.property Atom.Header.Directive.specification.ref)
  value := { format := Int, cardinality := exactly 1 }

end Atom.Header.Directive.Specification

end Anechoic.Model
```
