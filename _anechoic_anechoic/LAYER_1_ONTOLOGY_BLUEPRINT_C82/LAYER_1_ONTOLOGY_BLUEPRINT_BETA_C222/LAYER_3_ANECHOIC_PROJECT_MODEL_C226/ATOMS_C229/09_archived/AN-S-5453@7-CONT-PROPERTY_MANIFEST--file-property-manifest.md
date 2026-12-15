---
Atom Family: SPEC
Atom ID: AN-S-5453
Concern:
  Subject: File
  Path: Atom.Header.Carrier
  Relation: IS_PROPERTY_OF
Context:
  Template: property_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5453@6
  - AN-S-5453@5
  - AN-S-5453@4
  - AN-S-5453@1
  - AN-S-5453@2
  - AN-S-5453@3
State:
  Status: archived
  Version: 7
---

## Summary

File Property Manifest

## Meaning

File groups the name and path of the Atom’s file carrier.

## Formal Manifest

```lean
import LAYER_1_LEAN_EDSL_C224.model_manifest_anechoic_lean_edsl_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.property_manifest_carrier_property_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace Atom.Header.Carrier

def file : PropertyManifest where
  property := ⟨"File"⟩
  subject := .owned (.property Atom.Header.carrier.ref)
  cardinality := ⟨0, some 1⟩
  value := { cardinality := exactly 0 }

end Atom.Header.Carrier

end Anechoic.Model
```
