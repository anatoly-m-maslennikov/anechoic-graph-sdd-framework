---
Atom Family: SPEC
Atom ID: AN-S-5833
Context:
  Template: constraint_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5833@1
State:
  Status: active
  Version: 2
---

## Summary

Atom Role Consistency Population Constraint Manifest

## Formal Manifest

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.constraint_manifest_atom_revision_identity_population_constraint_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.node_manifest_atom_revision_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.CONSTRAINTS_WORKFLOWS_AND_LIFECYCLE_C235.constraint_manifest_population_constraint_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_manifest_is_constraint_for
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_manifest_relation_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

def atom_role_consistency : PopulationConstraint (AtomRevision × String) where
  name := "One Role per Atom ID"
  holds := List.Pairwise fun (left, left_role) (right, right_role) =>
    left.atom_id = right.atom_id → left_role = right_role

def atom_role_constraint_subject : ModelRelationFact :=
  ⟨atom_role_consistency.name, is_constraint_for, atom_revision.ref.name⟩

end Anechoic.Model
```

### Meaning

All revisions with the same Atom ID have the same Role.
