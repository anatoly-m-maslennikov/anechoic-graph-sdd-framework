---
Atom Family: SPEC
Atom ID: AN-S-5469
Concern:
  Subject: Header
  Path: Atom
  Relation: IS_PROPERTY_OF
Context:
  Template: property_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5469@6
  - AN-S-5469@5
  - AN-S-5469@4
  - AN-S-5469@1
  - AN-S-5469@2
  - AN-S-5469@3
State:
  Status: active
  Version: 7
---

## Summary

Atom.Header Declaration

## Meaning

Header holds an Atom's identifying and descriptive Properties.
Its nested Properties carry the values.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.node_declaration_atom_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace Atom

def header : PropertyDeclaration where
  property := ⟨"Header"⟩
  authority := "SSOT"
  subject := .owned (.node atom.ref)
  cardinality := exactly 1
  value := { cardinality := exactly 0 }

end Atom

end Anechoic.Model
```
