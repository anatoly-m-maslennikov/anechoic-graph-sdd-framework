---
Atom Family: SPEC
Atom ID: AN-S-5482
Context:
  Template: constraint_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5482@4
  - AN-S-5482@1
  - AN-S-5482@2
  - AN-S-5482@3
State:
  Status: active
  Version: 5
---

## Summary

Atom Summary Consistency Population Constraint Declaration

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.constraint_declaration_atom_revision_identity_population_constraint_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.node_declaration_atom_revision_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.CONSTRAINTS_WORKFLOWS_AND_LIFECYCLE_C235.constraint_declaration_population_constraint_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_declaration_is_constraint_for
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_declaration_relation_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

def atom_summary_consistency : PopulationConstraint (AtomRevision × Option String) where
  name := "One Summary per Atom ID"
  holds := List.Pairwise fun (left, left_summary) (right, right_summary) =>
    left.atom_id = right.atom_id →
      match left_summary, right_summary with
      | some first, some second => first = second
      | _, _ => True

def atom_summary_constraint_subject : ModelRelationFact :=
  ⟨atom_summary_consistency.name, is_constraint_for, atom_revision.ref.name⟩

end Anechoic.Model
```

### Meaning

Revisions of the same Atom ID agree on any Summary they declare.
A Draft can omit Summary.
