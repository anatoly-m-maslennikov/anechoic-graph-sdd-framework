---
Atom Family: SPEC
Atom ID: AN-S-5476
Context:
  Template: constraint_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5476@4
  - AN-S-5476@1
  - AN-S-5476@2
  - AN-S-5476@3
State:
  Status: active
  Version: 5
---

## Summary

Atom Revision Identity Population Constraint Declaration

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_declaration_atom_family_format
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.node_declaration_atom_revision_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.CONSTRAINTS_WORKFLOWS_AND_LIFECYCLE_C235.constraint_declaration_population_constraint_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_declaration_is_constraint_for
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_declaration_relation_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

structure AtomRevision where
  atom_id : String
  version : Nat
  family : AtomFamily
  status : String

def atom_revision_uniqueness : PopulationConstraint AtomRevision where
  name := "Unique Atom ID and Version"
  holds := fun revisions => (revisions.map fun revision => (revision.atom_id, revision.version)).Nodup

def atom_revision_identity_constraint_subject : ModelRelationFact :=
  ⟨atom_revision_uniqueness.name, is_constraint_for, atom_revision.ref.name⟩

end Anechoic.Model
```

### Meaning

Each Atom ID and Version pair identifies one revision.
Every lifecycle state participates in this check.
