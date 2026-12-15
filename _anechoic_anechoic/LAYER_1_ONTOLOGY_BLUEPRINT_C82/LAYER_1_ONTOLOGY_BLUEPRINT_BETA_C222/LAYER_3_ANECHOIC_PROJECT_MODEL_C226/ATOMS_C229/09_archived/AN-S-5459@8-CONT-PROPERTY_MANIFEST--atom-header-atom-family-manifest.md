---
Atom Family: SPEC
Atom ID: AN-S-5459
Concern:
  Subject: Role
  Path: Atom.Header.Identity
  Relation: IS_PROPERTY_OF
Context:
  Template: property_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5459@7
  - AN-S-5459@6
  - AN-S-5459@5
  - AN-S-5459@4
  - AN-S-5459@1
  - AN-S-5459@2
  - AN-S-5459@3
State:
  Status: archived
  Version: 8
---

## Summary

Atom.Header.Atom Family Manifest

## Meaning

Role distinguishes Specification, Project Config, Task, Issue, and Asset. The Atom Role Manifest defines the allowed Roles and derives the Atom ID and filename midfix.

## Formal Manifest

```lean
import LAYER_1_LEAN_EDSL_C224.model_manifest_anechoic_lean_edsl_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_property_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.property_manifest_atom_header_identity_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_manifest_atom_role_manifest
namespace Anechoic.Model
open Anechoic.RelationModel

namespace Atom.Header.Identity

def role : PropertyManifest where
  property := ⟨"Role"⟩
  subject := .owned (.property Atom.Header.identity.ref)
  after := some (Atom.Header.identity.ref.child "Node kind")
  cardinality := exactly 1
  value := {
    format := String
    cardinality := exactly 1
    rule := some (.closed_list atom_role_names)
    authority := some "SSOT"
  }

end Atom.Header.Identity

end Anechoic.Model
```
