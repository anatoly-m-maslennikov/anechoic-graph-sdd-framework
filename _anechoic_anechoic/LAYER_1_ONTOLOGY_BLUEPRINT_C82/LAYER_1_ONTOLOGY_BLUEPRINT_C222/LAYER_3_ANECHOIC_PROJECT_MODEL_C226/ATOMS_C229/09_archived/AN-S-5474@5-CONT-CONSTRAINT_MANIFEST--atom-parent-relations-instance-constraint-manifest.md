---
Atom Family: SPEC
Atom ID: AN-S-5474
Context:
  Template: constraint_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5474@4
  - AN-S-5474@1
  - AN-S-5474@2
  - AN-S-5474@3
State:
  Status: archived
  Version: 5
---

## Summary

Atom Parent Relations Instance Constraint Manifest

## Formal Manifest

```lean
import LAYER_1_LEAN_EDSL_C224.model_manifest_anechoic_lean_edsl_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_manifest_atom_relation_property_names
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.CONSTRAINTS_WORKFLOWS_AND_LIFECYCLE_C235.constraint_manifest_instance_constraint_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_manifest_is_child_of
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_manifest_is_contained_by
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

def atom_parent_relation_cardinality : Cardinality := ⟨1, some 2⟩

def atom_parent_relations_admitted (component_id atom_id : Option String) : Bool :=
  cardinality_allows atom_parent_relation_cardinality (component_id.toList.length + atom_id.toList.length)

def atom_parent_relations_constraint : InstanceConstraint (Option String × Option String) where
  name := "expected one or two parent Relations"
  properties := [atom_relation_property is_contained_by (exactly 1), atom_relation_property is_child_of (exactly 1)]
  holds := fun (component_id, atom_id) => atom_parent_relations_admitted component_id atom_id = true

end Anechoic.Model
```

### Meaning

Each Atom declares one or both parent Relations under Header.Relations. IS_CONTAINED_BY identifies a Component. IS_CHILD_OF identifies an Atom. Each key takes one reference. Other Relation keys do not enter this count.
