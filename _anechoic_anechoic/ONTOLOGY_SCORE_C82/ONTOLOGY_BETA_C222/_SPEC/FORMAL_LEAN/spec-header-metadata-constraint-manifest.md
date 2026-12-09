## Summary

Specification Tier and Viewpoint Instance Constraint Manifest

## Formal Manifest

```lean
def atom_context_viewpoint (family : AtomFamily) : PropertyManifest :=
  if family == .project_config then Atom.Header.Context.«Project Config».viewpoint
  else Atom.Header.Context.Specification.viewpoint

def spec_header_metadata_admitted (family : AtomFamily) (template : Option NodeRef)
    (tier : Option Int) (viewpoint : Option String) : Bool :=
  if family == .project_config then tier.isNone && viewpoint.all ontology_viewpoint_branch.admits
  else if family != .spec then tier.isNone && viewpoint.isNone
  else
    let required_tier := if template == some component_manifest_template.ref then some (1 : Int)
      else if template == some solution_template.ref || template == some axiom_template.ref then some 0
      else none
    let viewpoint_is_spec := template == some axiom_template.ref || template == some entry_manifest_template.ref
    let structure_template := spec_templates.any (fun entry =>
      some entry.ref == template && entry.ref.name.startsWith (structure_manifest_parent.source ++ "//"))
    tier.isSome && required_tier.all (fun value => tier == some value) &&
      (!viewpoint_is_spec || viewpoint.all (· == "SPEC")) &&
      (!structure_template || viewpoint.all structure_viewpoint_branch.admits)

def spec_header_metadata_constraint :
    InstanceConstraint (AtomFamily × Option NodeRef × Option Int × Option String) where
  name := "Specification Tier and Viewpoint"
  properties := [Atom.Header.family, Atom.Header.Context.template, Atom.Header.Context.Specification.tier,
    Atom.Header.Context.Specification.viewpoint, Atom.Header.Context.«Project Config».viewpoint]
  holds := fun (family, template, tier, viewpoint) => spec_header_metadata_admitted family template tier viewpoint = true
```

### Meaning

Each Specification has a Tier. Its Template can restrict the Viewpoint.
Structure Manifests use SWE. Project Config uses ONT when it supplies a Viewpoint.
