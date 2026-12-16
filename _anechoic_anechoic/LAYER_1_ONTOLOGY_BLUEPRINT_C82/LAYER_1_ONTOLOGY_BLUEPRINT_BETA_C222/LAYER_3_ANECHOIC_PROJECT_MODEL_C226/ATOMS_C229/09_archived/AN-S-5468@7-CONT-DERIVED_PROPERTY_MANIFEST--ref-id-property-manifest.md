---
Atom Family: SPEC
Atom ID: AN-S-5468
Concern:
  Subject: Ref ID
  Path: Atom.Header.Revision
  Relation: IS_PROPERTY_OF
Context:
  Template: derived_property_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5468@6
  - AN-S-5468@5
  - AN-S-5468@4
  - AN-S-5468@1
  - AN-S-5468@2
  - AN-S-5468@3
State:
  Status: archived
  Version: 7
---

## Summary

Ref ID Property Manifest

## Meaning

Ref ID derives from Atom ID, Version and Status. It is `ID@version` with `-draft` appended for Draft.
The Atom filename uses the Ref ID as its revision prefix.

## Formal Manifest

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.property_manifest_atom_header_state_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.property_manifest_atom_header_revision_updated_at_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace Atom.Header.Revision

def ref_id : PropertyManifest where
  property := ⟨"Ref ID"⟩
  subject := .owned (.property Atom.Header.revision.ref)
  after := some updated_at.ref
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1, authority := some "Derived" }

end Atom.Header.Revision

end Anechoic.Model
```
