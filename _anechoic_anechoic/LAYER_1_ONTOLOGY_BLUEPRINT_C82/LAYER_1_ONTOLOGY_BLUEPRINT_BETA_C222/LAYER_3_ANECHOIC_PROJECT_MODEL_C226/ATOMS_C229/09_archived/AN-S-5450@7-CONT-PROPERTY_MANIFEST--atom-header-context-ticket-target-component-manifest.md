---
Atom Family: SPEC
Atom ID: AN-S-5450
Concern:
  Subject: Component
  Path: Atom.Header.Directive.Ticket.Target
  Relation: IS_PROPERTY_OF
Context:
  Template: property_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5450@6
  - AN-S-5450@5
  - AN-S-5450@4
  - AN-S-5450@1
  - AN-S-5450@2
  - AN-S-5450@3
State:
  Status: archived
  Version: 7
---

## Summary

Atom.Header.Context.Ticket.Target.Component Manifest

## Meaning

Component is the ID of the Target Component.

## Formal Manifest

```lean
import LAYER_1_LEAN_EDSL_C224.model_manifest_anechoic_lean_edsl_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.property_manifest_atom_header_context_ticket_target_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace Atom.Header.Directive.Ticket.Target

def component : PropertyManifest where
  property := ⟨"Component"⟩
  subject := .owned (.property Atom.Header.Directive.Ticket.target.ref)
  value := {
    format := String
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.predicate (fun value =>
      (value.startsWith "C" && value.length > 1 &&
        (value.drop 1).toString.toList.all Char.isDigit) = true) (fun _ => inferInstance))
  }

end Atom.Header.Directive.Ticket.Target

end Anechoic.Model
```
