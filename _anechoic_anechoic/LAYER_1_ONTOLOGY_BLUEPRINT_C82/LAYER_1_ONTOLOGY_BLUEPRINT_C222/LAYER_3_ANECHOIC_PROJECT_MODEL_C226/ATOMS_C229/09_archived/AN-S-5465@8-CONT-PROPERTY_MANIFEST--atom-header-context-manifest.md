---
Atom Family: SPEC
Atom ID: AN-S-5465
Concern:
  Subject: Context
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
  - AN-S-5465@7
  - AN-S-5465@6
  - AN-S-5465@5
  - AN-S-5465@4
  - AN-S-5465@1
  - AN-S-5465@2
  - AN-S-5465@3
State:
  Status: archived
  Version: 8
---

## Summary

Atom.Header.Context Manifest

## Meaning

Directive groups the metadata supplied for an Atom’s role.
The Template is one of its Properties.

## Formal Manifest

```lean
import LAYER_1_LEAN_EDSL_C224.model_manifest_anechoic_lean_edsl_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.property_manifest_atom_header_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace Atom.Header

def directive : PropertyManifest where
  property := ⟨"Directive"⟩
  subject := .owned (.property Atom.header.ref)
  after := some (Atom.header.ref.child "Concern")
  value := { cardinality := exactly 0 }

end Atom.Header

end Anechoic.Model
```
