---
Atom Family: SPEC
Atom ID: AN-S-5460
Concern:
  Subject: Atom ID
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
  - AN-S-5460@9
  - AN-S-5460@8
  - AN-S-5460@7
  - AN-S-5460@6
  - AN-S-5460@5
  - AN-S-5460@4
  - AN-S-5460@1
  - AN-S-5460@2
  - AN-S-5460@3
State:
  Status: active
  Version: 10
---

## Summary

Atom.Header.Atom ID Declaration

## Meaning

ID identifies the Atom across Versions. Its segments are a two-letter uppercase Project prefix, the Role code, and at least three decimal digits. Hyphens separate the segments.
A reference to a specific revision pairs Atom ID with Version.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_property_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.property_declaration_atom_header_identity_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_declaration_atom_role_declaration
namespace Anechoic.Model
open Anechoic.RelationModel

namespace Atom.Header.Identity

def id : PropertyDeclaration where
  property := ⟨"ID"⟩
  authority := "SSOT"
  subject := .owned (.property Atom.Header.identity.ref)
  after := some (Atom.Header.identity.ref.child "Role")
  cardinality := exactly 1
  value := {
    format := String
    cardinality := exactly 1
    rule := some (.predicate (fun value =>
      (let uppercase := fun (char : Char) => 'A' ≤ char && char ≤ 'Z'
        match value.splitOn "-" with
        | [project_code, code, number] =>
          project_code.length == 2 && project_code.toList.all uppercase &&
            role_midfix_has_format code &&
            number.length ≥ 3 && number.toList.all Char.isDigit
        | _ => false) = true) (fun _ => inferInstance) (some "AN-S-100"))
  }

end Atom.Header.Identity

end Anechoic.Model
```
