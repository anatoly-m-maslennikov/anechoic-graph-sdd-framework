---
Atom Family: SPEC
Atom ID: AN-S-5439
Concern:
  Subject: Summary
  Path: Atom.Content
  Relation: IS_PROPERTY_OF
Context:
  Template: property_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5439@4
  - AN-S-5439@1
  - AN-S-5439@2
  - AN-S-5439@3
State:
  Status: archived
  Version: 5
---

## Summary

Atom.Content.Summary Manifest

## Meaning

Summary gives the Atom a short name.
A Draft may omit it. Later statuses require a Summary that supplies a filename slug.

## Formal Manifest

```lean
import LAYER_1_LEAN_EDSL_C224.model_manifest_anechoic_lean_edsl_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.property_manifest_atom_content_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace Atom.Content

def summary : PropertyManifest where
  property := ⟨"Summary"⟩
  subject := .owned (.property Atom.content.ref)
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end Atom.Content

end Anechoic.Model
```
