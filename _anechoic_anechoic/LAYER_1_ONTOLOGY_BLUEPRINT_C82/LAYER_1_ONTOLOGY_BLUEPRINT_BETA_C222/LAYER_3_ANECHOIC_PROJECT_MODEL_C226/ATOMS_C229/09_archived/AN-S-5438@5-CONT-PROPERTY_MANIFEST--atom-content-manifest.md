---
Atom Family: SPEC
Atom ID: AN-S-5438
Concern:
  Subject: Content
  Path: Atom
  Relation: IS_PROPERTY_OF
Context:
  Template: property_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5438@4
  - AN-S-5438@1
  - AN-S-5438@2
  - AN-S-5438@3
State:
  Status: archived
  Version: 5
---

## Summary

Atom.Content Manifest

## Meaning

Content holds the body of an Atom.
Its nested Properties carry the values.

## Formal Manifest

```lean
import LAYER_1_LEAN_EDSL_C224.model_manifest_anechoic_lean_edsl_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.node_manifest_atom_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace Atom

def content : PropertyManifest where
  property := ⟨"Content"⟩
  subject := .owned (.node atom.ref)
  after := some ⟨some atom.ref, ["Header"]⟩
  cardinality := exactly 1
  value := { cardinality := exactly 0 }

end Atom

end Anechoic.Model
```
