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
  - AN-S-5499@5
  - AN-S-5499@4
  - AN-S-5499@1
  - AN-S-5499@2
  - AN-S-5499@3
State:
  Status: archived
  Version: 6
---

## Summary

Component Manifest Container Instance Constraint Manifest

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5466
import Anechoic.Atoms.AN_S_5475
import Anechoic.Atoms.AN_S_5485
import Anechoic.Atoms.AN_S_5649
import Anechoic.Atoms.AN_S_5708
import Anechoic.Atoms.AN_S_5709
import Anechoic.Atoms.AN_S_5711
import Anechoic.Atoms.AN_S_5712
import Anechoic.Atoms.AN_S_5789
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5824
def component_manifest_container_admitted (template : Option NodeRef) (component_id : Option String) : Bool :=
  component_id.isSome || ![component_manifest_template.ref, endpoint_manifest_template.ref,
    entry_manifest_template.ref, axiom_template.ref].any (template_in_branch template)

def component_manifest_container_constraint : InstanceConstraint (Option NodeRef × Option String) where
  name := "Template requires a Component container"
  properties := [Atom.Header.Directive.template, atom_relation_property is_contained_by (exactly 1)]
  holds := fun (template, component_id) => component_manifest_container_admitted template component_id = true
```

### Meaning

Component, Endpoint, and Entry Manifests and their narrower Templates belong directly to a Component.
An Axiom belongs to the Project Component, whose role is resolved by the Project.
These Atoms can also declare a parent Atom through IS_CHILD_OF.
