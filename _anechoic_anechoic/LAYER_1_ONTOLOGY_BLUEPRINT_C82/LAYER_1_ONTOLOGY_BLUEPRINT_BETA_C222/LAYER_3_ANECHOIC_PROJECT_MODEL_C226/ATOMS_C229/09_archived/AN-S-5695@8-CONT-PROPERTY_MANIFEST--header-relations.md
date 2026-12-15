---
Atom Family: SPEC
Atom ID: AN-S-5695
Concern:
  Subject: Relations
  Path: Atom.Header
  Relation: IS_PROPERTY_OF
Context:
  Template: property_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5695@7
  - AN-S-5695@6
  - AN-S-5695@5
  - AN-S-5695@4
  - AN-S-5695@1
  - AN-S-5695@2
  - AN-S-5695@3
State:
  Status: archived
  Version: 8
---

## Summary

Header.Relations

## Meaning

Every Atom groups its Relation references under Header.Relations.
IS_CONTAINED_BY names its Component container. IS_CHILD_OF names its parent Atom. Supply one or both.
The Relation catalog supplies other permitted keys and their rules.
The database materializes all Relations, including computed counterparts. Atom headers carry only authored references.

## Formal Manifest

```lean
import LAYER_1_LEAN_EDSL_C224.model_manifest_anechoic_lean_edsl_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.property_manifest_atom_header_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace Atom.Header

def relations : PropertyManifest where
  property := ⟨"Relations"⟩
  subject := .owned (.property Atom.header.ref)
  after := some (Atom.header.ref.child "Directive")
  cardinality := exactly 1
  child_names := some .relation_catalog
  value := { cardinality := exactly 0 }

end Atom.Header

end Anechoic.Model
```
