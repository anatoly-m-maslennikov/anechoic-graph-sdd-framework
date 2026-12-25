---
Atom Family: SPEC
Atom ID: AN-S-5464
Concern:
  Subject: Subject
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
  - AN-S-5464@4
  - AN-S-5464@1
  - AN-S-5464@2
  - AN-S-5464@3
State:
  Status: archived
  Version: 5
---

## Summary

Atom.Header.Concern.Subject Manifest

## Meaning

The Subject names the concern addressed by the Atom.
Use the name from the Atom’s concern declaration.

## Formal Manifest

```lean
import LAYER_1_LEAN_EDSL_C224.model_manifest_anechoic_lean_edsl_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.property_manifest_atom_header_concern_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace Atom.Header.Concern

def subject : PropertyManifest where
  property := ⟨"Subject"⟩
  subject := .owned (.property Atom.Header.concern.ref)
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end Atom.Header.Concern

end Anechoic.Model
```
