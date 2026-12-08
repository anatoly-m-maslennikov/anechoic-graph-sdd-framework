## Summary

Specification Tier and Viewpoint Instance Constraint Manifest

## Formal Manifest

```lean
def spec_header_metadata_admitted (family : AtomFamily) (template : Option NodeRef)
    (tier : Option Int) (viewpoint : Option String) : Bool :=
  if family != .spec then tier.isNone && viewpoint.isNone
  else
    let required_tier := if template == some component_manifest_template.ref then some (1 : Int)
      else if template == some solution_template.ref || template == some axiom_template.ref then some 0
      else none
    let viewpoint_is_spec := template == some axiom_template.ref || template == some entry_manifest_template.ref
    tier.isSome && required_tier.all (fun value => tier == some value) &&
      (!viewpoint_is_spec || viewpoint.all (· == "SPEC"))

def spec_header_metadata_constraint :
    InstanceConstraint (AtomFamily × Option NodeRef × Option Int × Option String) where
  name := "Specification Tier and Viewpoint"
  properties := [Atom.Header.family, Atom.Header.Context.template, Atom.Header.tier, Atom.Header.Context.viewpoint]
  holds := fun (family, template, tier, viewpoint) => spec_header_metadata_admitted family template tier viewpoint = true
```

### Meaning

Each Specification has a Tier and can name a Viewpoint.
Axiom, Component Manifest, Solution, and Entry Manifest apply their declared refinements.
