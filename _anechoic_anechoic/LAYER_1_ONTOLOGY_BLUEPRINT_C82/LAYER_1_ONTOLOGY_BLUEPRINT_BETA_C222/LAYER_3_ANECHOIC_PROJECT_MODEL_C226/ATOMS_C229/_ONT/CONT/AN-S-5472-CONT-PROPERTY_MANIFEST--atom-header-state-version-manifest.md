---
Atom Family: SPEC
Atom ID: AN-S-5472
Concern:
  Subject: Version
  Path: Atom.Header.State
  Relation: IS_PROPERTY_OF
Context:
  Template: property_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5472@7
  - AN-S-5472@6
  - AN-S-5472@5
  - AN-S-5472@4
  - AN-S-5472@1
  - AN-S-5472@2
  - AN-S-5472@3
State:
  Status: active
  Version: 8
---

## Summary

Atom.Header.State.Version Manifest

## Meaning

Version distinguishes revisions of the same Atom.
An exact revision reference pairs Version with Atom ID.

## Formal Manifest

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.property_manifest_atom_header_state_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace Atom.Header.Revision

def version : PropertyManifest where
  property := ⟨"version"⟩
  authority := "SSOT"
  subject := .owned (.property Atom.Header.revision.ref)
  after := some (Atom.Header.revision.ref.child "status")
  cardinality := exactly 1
  value := {
    format := Nat
    cardinality := exactly 1
    rule := some (.predicate (fun version => 1 ≤ version) (fun _ => inferInstance) (some 1))
  }

end Atom.Header.Revision

end Anechoic.Model
```
