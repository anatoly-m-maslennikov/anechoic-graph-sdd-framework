---
Atom Family: SPEC
Atom ID: AN-S-5441
Concern:
  Subject: Project Config
  Path: Atom.Header.Directive
  Relation: IS_PROPERTY_OF
Context:
  Template: property_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5441@6
  - AN-S-5441@5
  - AN-S-5441@4
  - AN-S-5441@1
  - AN-S-5441@2
  - AN-S-5441@3
State:
  Status: archived
  Version: 7
---

## Summary

Atom.Header.Context.Project Config Manifest

## Meaning

Project Config groups Context Properties for that role.

## Formal Manifest

```lean
import LAYER_1_LEAN_EDSL_C224.model_manifest_anechoic_lean_edsl_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.property_manifest_atom_header_context_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace Atom.Header.Directive

def project_config : PropertyManifest where
  property := ⟨"Project Config"⟩
  subject := .owned (.property Atom.Header.directive.ref)
  after := some (Atom.Header.directive.ref.child "Asset")
  value := { cardinality := exactly 0 }

end Atom.Header.Directive

end Anechoic.Model
```
