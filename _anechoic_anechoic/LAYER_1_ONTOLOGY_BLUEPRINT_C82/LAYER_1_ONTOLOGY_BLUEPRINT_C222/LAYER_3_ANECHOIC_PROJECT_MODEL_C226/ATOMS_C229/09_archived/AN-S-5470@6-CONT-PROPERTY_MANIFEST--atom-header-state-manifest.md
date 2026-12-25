---
Atom Family: SPEC
Atom ID: AN-S-5470
Concern:
  Subject: State
  Path: Atom.Header
  Relation: IS_PROPERTY_OF
Context:
  Template: property_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5470@5
  - AN-S-5470@4
  - AN-S-5470@1
  - AN-S-5470@2
  - AN-S-5470@3
State:
  Status: archived
  Version: 6
---

## Summary

Atom.Header.State Manifest

## Meaning

Revision groups status, version, and update metadata.
Its nested Properties carry the values.

## Formal Manifest

```lean
import LAYER_1_LEAN_EDSL_C224.model_manifest_anechoic_lean_edsl_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.property_manifest_atom_header_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace Atom.Header

def revision : PropertyManifest where
  property := ⟨"Revision"⟩
  subject := .owned (.property Atom.header.ref)
  after := some (Atom.header.ref.child "Relations")
  cardinality := exactly 1
  value := { cardinality := exactly 0 }

end Atom.Header

end Anechoic.Model
```
