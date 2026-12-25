---
Atom Family: SPEC
Atom ID: AN-S-5832
Context:
  Template: property_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5832@4
  - AN-S-5832@3
  - AN-S-5832@2
  - AN-S-5832@1
State:
  Status: active
  Version: 5
---

## Summary

Atom.Header.Revision.updated_at Declaration

## Meaning

An Atom revision can record when it was last updated. If supplied, the value is an ISO 8601 timestamp with a time zone.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.property_declaration_atom_header_state_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace Atom.Header.Revision

def updated_at : PropertyDeclaration where
  property := ⟨"updated_at"⟩
  authority := "SSOT"
  subject := .owned (.property Atom.Header.revision.ref)
  after := some (Atom.Header.revision.ref.child "version")
  cardinality := ⟨0, some 1⟩
  value := {
    format := String
    cardinality := exactly 1
    rule := some zoned_iso8601
  }

end Atom.Header.Revision

end Anechoic.Model
```
