---
Atom Family: SPEC
Atom ID: AN-S-5454
Concern:
  Subject: Name
  Path: Atom.Header.Carrier.File
  Relation: IS_PROPERTY_OF
Context:
  Template: derived_property_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5454@6
  - AN-S-5454@5
  - AN-S-5454@4
  - AN-S-5454@1
  - AN-S-5454@2
  - AN-S-5454@3
State:
  Status: archived
  Version: 7
---

## Summary

Name Property Manifest

## Meaning

Name records the filename of the Atom’s file carrier.

## Formal Manifest

```lean
import LAYER_1_LEAN_EDSL_C224.model_manifest_anechoic_lean_edsl_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.property_manifest_file_property_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace Atom.Header.Carrier.File

def name : PropertyManifest where
  property := ⟨"Name"⟩
  subject := .owned (.property Atom.Header.Carrier.file.ref)
  after := some (Atom.Header.Carrier.file.ref.child "Path")
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1, authority := some "Derived" }

end Atom.Header.Carrier.File

end Anechoic.Model
```
