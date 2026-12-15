---
Atom Family: SPEC
Atom ID: AN-S-5466
Concern:
  Subject: Template
  Path: Atom.Header.Directive
  Relation: IS_PROPERTY_OF
Context:
  Template: property_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C228
  IS_REPLACEMENT_FOR:
  - AN-S-5466@6
  - AN-S-5466@5
  - AN-S-5466@4
  - AN-S-5466@1
  - AN-S-5466@2
  - AN-S-5466@3
State:
  Status: archived
  Version: 7
---

## Summary

Atom.Header.Context.Template Manifest

## Meaning

Template names the template applied to the Atom.
The template determines its sections.

## Formal Manifest

```lean
import LAYER_1_LEAN_EDSL_C224.model_manifest_anechoic_lean_edsl_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.property_manifest_atom_header_context_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace Atom.Header.Directive

def template : PropertyManifest where
  property := ⟨"Template"⟩
  subject := .owned (.property Atom.Header.directive.ref)
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end Atom.Header.Directive

end Anechoic.Model
```
