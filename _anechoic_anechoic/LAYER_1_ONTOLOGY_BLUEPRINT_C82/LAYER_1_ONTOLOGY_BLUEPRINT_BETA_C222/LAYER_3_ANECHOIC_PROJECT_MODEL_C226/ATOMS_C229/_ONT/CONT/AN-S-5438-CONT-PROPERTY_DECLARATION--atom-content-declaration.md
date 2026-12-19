---
Atom Family: SPEC
Atom ID: AN-S-5438
Concern:
  Subject: Content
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
  - AN-S-5438@6
  - AN-S-5438@5
  - AN-S-5438@4
  - AN-S-5438@1
  - AN-S-5438@2
  - AN-S-5438@3
State:
  Status: active
  Version: 7
---

## Summary

Atom.Content Declaration

## Meaning

Content holds the body of an Atom.
Its nested Properties carry the values.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.node_declaration_atom_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace Atom

def content : PropertyDeclaration where
  property := ⟨"Content"⟩
  authority := "SSOT"
  subject := .owned (.node atom.ref)
  after := some ⟨some atom.ref, ["Header"]⟩
  cardinality := exactly 1
  value := { cardinality := exactly 0 }

end Atom

end Anechoic.Model
```
