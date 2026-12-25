---
Atom Family: SPEC
Atom ID: AN-S-5459
Concern:
  Subject: Role
  Path: Atom.Header.Identity
  Relation: IS_PROPERTY_OF
Context:
  Template: property_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5459@9
  - AN-S-5459@8
  - AN-S-5459@7
  - AN-S-5459@6
  - AN-S-5459@5
  - AN-S-5459@4
  - AN-S-5459@1
  - AN-S-5459@2
  - AN-S-5459@3
State:
  Status: active
  Version: 10
---

## Summary

Atom.Header.Atom Family Declaration

## Meaning

Role distinguishes Specification, Project Config, Task, Issue, and Asset. The Atom Role Declaration defines the allowed Roles and derives the Atom ID and filename midfix.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_property_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.property_declaration_atom_header_identity_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_declaration_atom_role_declaration
namespace Anechoic.Model
open Anechoic.RelationModel

namespace Atom.Header.Identity

def role : PropertyDeclaration where
  property := ⟨"Role"⟩
  authority := "SSOT"
  subject := .owned (.property Atom.Header.identity.ref)
  after := some (Atom.Header.identity.ref.child "Node kind")
  cardinality := exactly 1
  value := {
    format := String
    cardinality := exactly 1
    rule := some (.closed_list atom_role_names)
  }

end Atom.Header.Identity

end Anechoic.Model
```
