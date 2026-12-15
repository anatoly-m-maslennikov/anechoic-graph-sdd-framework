---
Atom Family: SPEC
Atom ID: AN-S-5449
Concern:
  Subject: Priority
  Path: Atom.Header.Directive.Ticket
  Relation: IS_PROPERTY_OF
Context:
  Template: property_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5449@6
  - AN-S-5449@5
  - AN-S-5449@4
  - AN-S-5449@1
  - AN-S-5449@2
  - AN-S-5449@3
State:
  Status: archived
  Version: 7
---

## Summary

Atom.Header.Context.Ticket.Priority Manifest

## Meaning

A Ticket can declare one integer Priority.

## Formal Manifest

```lean
import LAYER_1_LEAN_EDSL_C224.model_manifest_anechoic_lean_edsl_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.property_manifest_atom_header_context_ticket_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace Atom.Header.Directive.Ticket

def priority : PropertyManifest where
  property := ⟨"Priority"⟩
  subject := .owned (.property Atom.Header.Directive.ticket.ref)
  after := some (Atom.Header.Directive.ticket.ref.child "Label")
  value := { format := Int, cardinality := exactly 1, authority := some "SSOT" }

end Atom.Header.Directive.Ticket

end Anechoic.Model
```
