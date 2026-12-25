---
Atom Family: SPEC
Atom ID: AN-S-5464
Concern:
  Subject: Subject
  Path: Atom.Header.Concern
  Relation: IS_PROPERTY_OF
Context:
  Template: property_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5464@6
  - AN-S-5464@5
  - AN-S-5464@4
  - AN-S-5464@1
  - AN-S-5464@2
  - AN-S-5464@3
State:
  Status: active
  Version: 7
---

## Summary

Atom.Header.Concern.Subject Declaration

## Meaning

The Subject names the concern addressed by the Atom.
Use the name from the Atom’s concern declaration.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.property_declaration_atom_header_concern_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace Atom.Header.Concern

def subject : PropertyDeclaration where
  property := ⟨"Subject"⟩
  authority := "SSOT"
  subject := .owned (.property Atom.Header.concern.ref)
  value := { format := String, cardinality := exactly 1 }

end Atom.Header.Concern

end Anechoic.Model
```
