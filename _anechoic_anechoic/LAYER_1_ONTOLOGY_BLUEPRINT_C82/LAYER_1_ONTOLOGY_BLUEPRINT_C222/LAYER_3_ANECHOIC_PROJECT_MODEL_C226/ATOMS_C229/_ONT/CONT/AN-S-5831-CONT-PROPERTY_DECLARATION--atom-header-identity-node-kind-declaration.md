---
Atom Family: SPEC
Atom ID: AN-S-5831
Context:
  Template: property_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5831@3
  - AN-S-5831@2
  - AN-S-5831@1
State:
  Status: active
  Version: 4
---

## Summary

Atom.Header.Identity.Node kind Declaration

## Meaning

Node kind names the Model Node that defines an Atom.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_property_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.property_declaration_atom_header_identity_declaration
namespace Anechoic.Model
open Anechoic.RelationModel

namespace Atom.Header.Identity

def node_kind : PropertyDeclaration where
  property := ⟨"Node kind"⟩
  authority := "SSOT"
  subject := .owned (.property Atom.Header.identity.ref)
  cardinality := exactly 1
  value := {
    format := String
    cardinality := exactly 1
    rule := some (.closed_list ["Atom"])
  }

end Atom.Header.Identity

end Anechoic.Model
```
