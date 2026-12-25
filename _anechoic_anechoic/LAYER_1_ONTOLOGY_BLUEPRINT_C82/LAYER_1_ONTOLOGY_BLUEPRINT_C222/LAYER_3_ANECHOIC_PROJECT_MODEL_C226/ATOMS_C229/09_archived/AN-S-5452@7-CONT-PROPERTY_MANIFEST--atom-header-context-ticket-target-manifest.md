---
Atom Family: SPEC
Atom ID: AN-S-5452
Concern:
  Subject: Target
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
  - AN-S-5452@6
  - AN-S-5452@5
  - AN-S-5452@4
  - AN-S-5452@1
  - AN-S-5452@2
  - AN-S-5452@3
State:
  Status: archived
  Version: 7
---

## Summary

Atom.Header.Context.Ticket.Target Manifest

## Meaning

A Ticket Target names a Component, an API Endpoint, or both.

## Formal Manifest

```lean
import LAYER_1_LEAN_EDSL_C224.model_manifest_anechoic_lean_edsl_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.property_manifest_atom_header_context_ticket_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace Atom.Header.Directive.Ticket

def target : PropertyManifest where
  property := ⟨"Target"⟩
  subject := .owned (.property Atom.Header.Directive.ticket.ref)
  after := some (Atom.Header.Directive.ticket.ref.child "Priority")
  value := { cardinality := exactly 0 }

end Atom.Header.Directive.Ticket

end Anechoic.Model
```
