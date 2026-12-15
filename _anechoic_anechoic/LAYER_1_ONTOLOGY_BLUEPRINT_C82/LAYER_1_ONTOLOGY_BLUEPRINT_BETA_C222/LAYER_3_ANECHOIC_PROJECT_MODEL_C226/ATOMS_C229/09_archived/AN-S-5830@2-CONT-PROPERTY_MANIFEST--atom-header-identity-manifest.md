---
Atom Family: SPEC
Atom ID: AN-S-5830
Context:
  Template: property_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5830@1
State:
  Status: archived
  Version: 2
---

## Summary

Atom.Header.Identity Manifest

## Meaning

Identity groups the Node kind, Role, and Atom ID.

## Formal Manifest

```lean
import LAYER_1_LEAN_EDSL_C224.model_manifest_anechoic_lean_edsl_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.property_manifest_atom_header_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace Atom.Header

def identity : PropertyManifest where
  property := ⟨"Identity"⟩
  subject := .owned (.property Atom.header.ref)
  cardinality := exactly 1
  value := { cardinality := exactly 0 }

end Atom.Header

end Anechoic.Model
```
