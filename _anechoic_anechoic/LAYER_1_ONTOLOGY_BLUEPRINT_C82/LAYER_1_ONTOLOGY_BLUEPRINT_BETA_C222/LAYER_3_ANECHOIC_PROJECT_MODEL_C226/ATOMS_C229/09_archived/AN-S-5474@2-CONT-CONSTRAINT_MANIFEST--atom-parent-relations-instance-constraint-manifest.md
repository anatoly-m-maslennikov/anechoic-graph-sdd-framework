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
  - AN-S-5474@1
State:
  Status: archived
  Version: 2
---

## Summary

Atom Parent Relations Instance Constraint Manifest

## Formal Manifest

```lean
def atom_parent_relation_cardinality : Cardinality := ⟨1, some 2⟩

def atom_parent_relations_admitted (component_id atom_id : Option String) : Bool :=
  cardinality_allows atom_parent_relation_cardinality (component_id.toList.length + atom_id.toList.length)

def atom_parent_relations_constraint : InstanceConstraint (Option String × Option String) where
  name := "expected one or two parent Relations"
  properties := [atom_relation_property is_contained_by (exactly 1), atom_relation_property is_child_of (exactly 1)]
  holds := fun (component_id, atom_id) => atom_parent_relations_admitted component_id atom_id = true
```

### Meaning

Each Atom declares one or both parent Relations under Header.Relations. IS_CONTAINED_BY identifies a Component. IS_CHILD_OF identifies an Atom. Each key takes one reference. Other Relation keys do not enter this count.
