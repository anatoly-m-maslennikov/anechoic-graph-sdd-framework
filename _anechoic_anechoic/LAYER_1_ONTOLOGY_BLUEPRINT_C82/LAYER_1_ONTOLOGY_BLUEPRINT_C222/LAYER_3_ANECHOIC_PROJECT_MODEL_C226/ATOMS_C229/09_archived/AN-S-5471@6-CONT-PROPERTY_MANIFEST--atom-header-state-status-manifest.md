---
Atom Family: SPEC
Atom ID: AN-S-5471
Concern:
  Subject: Status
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
  - AN-S-5471@5
  - AN-S-5471@4
  - AN-S-5471@1
  - AN-S-5471@2
  - AN-S-5471@3
State:
  Status: archived
  Version: 6
---

## Summary

Atom.Header.State.Status Manifest

## Meaning

Status records the Atom's lifecycle state.
`Status :: active` declares an allowed String value for this open list.
The Status Manifests assign values and groups by Atom family.

## Formal Manifest

```lean
import LAYER_1_LEAN_EDSL_C224.model_manifest_anechoic_lean_edsl_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.property_manifest_atom_header_state_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace Atom.Header.Revision

def status : PropertyManifest where
  property := ⟨"status"⟩
  subject := .owned (.property Atom.Header.revision.ref)
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1, rule := some .open_list }

end Atom.Header.Revision

end Anechoic.Model
```
