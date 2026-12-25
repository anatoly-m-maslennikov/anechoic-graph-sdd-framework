---
Atom Family: SPEC
Atom ID: AN-S-5468
Concern:
  Subject: Ref ID
  Path: Atom.Header.Revision
  Relation: IS_PROPERTY_OF
Context:
  Template: derived_property_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5468@7
  - AN-S-5468@5
  - AN-S-5468@4
  - AN-S-5468@1
  - AN-S-5468@2
  - AN-S-5468@3
State:
  Status: active
  Version: 8
---

## Summary

Ref ID Property Declaration

## Meaning

Ref ID derives from Atom ID, Version and Status. It is `ID@version` with `-draft` appended for Draft.
The Atom filename uses the Ref ID as its revision prefix.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.property_declaration_atom_header_state_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.property_declaration_atom_header_revision_updated_at_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_property_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.constraint_declaration_atom_revision_identity_population_constraint_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.constraint_declaration_atom_status_instance_constraint_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_declaration_status_group_declaration
namespace Anechoic.Model
open Anechoic.RelationModel

namespace Atom.Header.Revision

def ref_id : PropertyDeclaration where
  property := ⟨"Ref ID"⟩
  authority := "Derived"
  subject := .owned (.property Atom.Header.revision.ref)
  after := some updated_at.ref
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1 }
  formula := some {
    input := AtomRevision
    evaluate := fun revision =>
      let ref := s!"{revision.atom_id}@{revision.version}"
      if atom_status_in_group revision.family revision.status .editing then ref ++ "-draft" else ref
  }

end Atom.Header.Revision

end Anechoic.Model
```
