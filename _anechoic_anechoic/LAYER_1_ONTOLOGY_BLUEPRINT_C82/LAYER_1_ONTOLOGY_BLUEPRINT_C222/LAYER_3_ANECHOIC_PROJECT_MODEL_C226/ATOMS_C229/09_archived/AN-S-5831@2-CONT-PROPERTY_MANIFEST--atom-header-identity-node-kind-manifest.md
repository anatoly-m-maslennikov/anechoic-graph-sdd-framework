---
Atom Family: SPEC
Atom ID: AN-S-5831
Context:
  Template: property_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5831@1
State:
  Status: archived
  Version: 2
---

## Summary

Atom.Header.Identity.Node kind Manifest

## Meaning

Node kind names the Model Node that defines an Atom.

## Formal Manifest

```lean
import LAYER_1_LEAN_EDSL_C224.model_manifest_anechoic_lean_edsl_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_property_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.property_manifest_atom_header_identity_manifest
namespace Anechoic.Model
open Anechoic.RelationModel

namespace Atom.Header.Identity

def node_kind : PropertyManifest where
  property := ⟨"Node kind"⟩
  subject := .owned (.property Atom.Header.identity.ref)
  cardinality := exactly 1
  value := {
    format := String
    cardinality := exactly 1
    rule := some (.closed_list ["Atom"])
    authority := some "SSOT"
  }

end Atom.Header.Identity

end Anechoic.Model
```
