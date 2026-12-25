---
Atom Family: SPEC
Atom ID: AN-S-5463
Concern:
  Subject: Relation
  Path: Atom.Header.Concern
  Relation: IS_PROPERTY_OF
Context:
  Template: property_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5463@4
  - AN-S-5463@1
  - AN-S-5463@2
  - AN-S-5463@3
State:
  Status: archived
  Version: 5
---

## Summary

Atom.Header.Concern.Relation Manifest

## Meaning

The Relation describes how the Subject relates to the target.
The concern declaration supplies the Relation name.

## Formal Manifest

```lean
import LAYER_1_LEAN_EDSL_C224.model_manifest_anechoic_lean_edsl_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.property_manifest_atom_header_concern_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace Atom.Header.Concern

def relation : PropertyManifest where
  property := ⟨"Relation"⟩
  subject := .owned (.property Atom.Header.concern.ref)
  after := some (Atom.Header.concern.ref.child "Path")
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end Atom.Header.Concern

end Anechoic.Model
```
