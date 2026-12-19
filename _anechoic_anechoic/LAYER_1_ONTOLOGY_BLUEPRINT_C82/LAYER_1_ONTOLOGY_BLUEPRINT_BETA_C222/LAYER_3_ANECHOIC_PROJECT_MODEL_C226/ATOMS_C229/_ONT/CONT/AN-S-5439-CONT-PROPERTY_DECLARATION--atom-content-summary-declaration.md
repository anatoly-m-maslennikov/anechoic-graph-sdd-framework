---
Atom Family: SPEC
Atom ID: AN-S-5439
Concern:
  Subject: Summary
  Path: Atom.Content
  Relation: IS_PROPERTY_OF
Context:
  Template: property_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5439@6
  - AN-S-5439@5
  - AN-S-5439@4
  - AN-S-5439@1
  - AN-S-5439@2
  - AN-S-5439@3
State:
  Status: active
  Version: 7
---

## Summary

Atom.Content.Summary Declaration

## Meaning

Summary gives the Atom a short name.
A Draft may omit it. Later statuses require a Summary that supplies a filename slug.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.property_declaration_atom_content_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace Atom.Content

def summary : PropertyDeclaration where
  property := ⟨"Summary"⟩
  authority := "SSOT"
  subject := .owned (.property Atom.content.ref)
  value := { format := String, cardinality := exactly 1 }

end Atom.Content

end Anechoic.Model
```
