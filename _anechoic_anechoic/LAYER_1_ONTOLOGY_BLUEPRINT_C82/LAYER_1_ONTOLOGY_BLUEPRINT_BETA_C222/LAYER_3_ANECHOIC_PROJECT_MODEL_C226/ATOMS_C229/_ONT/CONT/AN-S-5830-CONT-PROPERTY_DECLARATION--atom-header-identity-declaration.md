---
Atom Family: SPEC
Atom ID: AN-S-5830
Context:
  Template: property_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5830@3
  - AN-S-5830@2
  - AN-S-5830@1
State:
  Status: active
  Version: 4
---

## Summary

Atom.Header.Identity Declaration

## Meaning

Identity groups the Node kind, Role, and Atom ID.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.property_declaration_atom_header_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace Atom.Header

def identity : PropertyDeclaration where
  property := ⟨"Identity"⟩
  authority := "SSOT"
  subject := .owned (.property Atom.header.ref)
  cardinality := exactly 1
  value := { cardinality := exactly 0 }

end Atom.Header

end Anechoic.Model
```
