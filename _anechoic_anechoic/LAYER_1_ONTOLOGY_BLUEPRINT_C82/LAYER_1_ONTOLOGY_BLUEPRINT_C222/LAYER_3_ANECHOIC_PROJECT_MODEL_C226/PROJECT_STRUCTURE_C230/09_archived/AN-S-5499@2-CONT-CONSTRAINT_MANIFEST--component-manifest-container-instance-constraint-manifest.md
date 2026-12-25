---
Atom Family: SPEC
Atom ID: AN-S-5499
Context:
  Template: constraint_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C230
  IS_REPLACEMENT_FOR:
  - AN-S-5499@1
State:
  Status: archived
  Version: 2
---

## Summary

Component Manifest Container Instance Constraint Manifest

## Formal Manifest

```lean
def component_manifest_container_admitted (template : Option NodeRef) (component_id : Option String) : Bool :=
  component_id.isSome || ![component_manifest_template.ref, endpoint_manifest_template.ref,
    entry_manifest_template.ref, axiom_template.ref].any (template_in_branch template)

def component_manifest_container_constraint : InstanceConstraint (Option NodeRef × Option String) where
  name := "Template requires a Component container"
  properties := [Atom.Header.Context.template, atom_relation_property is_contained_by (exactly 1)]
  holds := fun (template, component_id) => component_manifest_container_admitted template component_id = true
```

### Meaning

Component, Endpoint, and Entry Manifests and their narrower Templates belong directly to a Component.
An Axiom belongs to the Project Component, whose role is resolved by the Project.
These Atoms can also declare a parent Atom through IS_CHILD_OF.
