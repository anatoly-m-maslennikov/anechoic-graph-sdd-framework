---
Atom Family: SPEC
Atom ID: AN-S-5456
Concern:
  Subject: Carrier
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
  - AN-S-5456@6
  - AN-S-5456@5
  - AN-S-5456@4
  - AN-S-5456@1
  - AN-S-5456@2
  - AN-S-5456@3
State:
  Status: archived
  Version: 7
---

## Summary

Carrier Property Manifest

## Meaning

Carrier groups the file carrier recorded for the Atom.

## Formal Manifest

```lean
import LAYER_1_LEAN_EDSL_C224.model_manifest_anechoic_lean_edsl_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.property_manifest_atom_header_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace Atom.Header

def carrier : PropertyManifest where
  property := ⟨"Carrier"⟩
  subject := .owned (.property Atom.header.ref)
  after := some (Atom.header.ref.child "Revision")
  cardinality := ⟨0, some 1⟩
  value := { cardinality := exactly 0 }

end Atom.Header

end Anechoic.Model
```
