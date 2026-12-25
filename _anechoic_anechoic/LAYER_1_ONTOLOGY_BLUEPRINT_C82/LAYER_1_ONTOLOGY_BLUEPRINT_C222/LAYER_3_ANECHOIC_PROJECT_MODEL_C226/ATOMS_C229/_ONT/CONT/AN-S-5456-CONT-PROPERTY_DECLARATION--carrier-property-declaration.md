---
Atom Family: SPEC
Atom ID: AN-S-5456
Concern:
  Subject: Carrier
  Path: Atom.Header
  Relation: IS_PROPERTY_OF
Context:
  Template: property_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5456@8
  - AN-S-5456@7
  - AN-S-5456@6
  - AN-S-5456@5
  - AN-S-5456@4
  - AN-S-5456@1
  - AN-S-5456@2
  - AN-S-5456@3
State:
  Status: active
  Version: 9
---

## Summary

Carrier Property Declaration

## Meaning

Carrier groups the file carrier recorded for the Atom.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.property_declaration_atom_header_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace Atom.Header

def carrier : PropertyDeclaration where
  property := ⟨"Carrier"⟩
  authority := "SSOT"
  subject := .owned (.property Atom.header.ref)
  after := some (Atom.header.ref.child "Revision")
  cardinality := ⟨0, some 1⟩
  value := { cardinality := exactly 0 }

end Atom.Header

end Anechoic.Model
```
