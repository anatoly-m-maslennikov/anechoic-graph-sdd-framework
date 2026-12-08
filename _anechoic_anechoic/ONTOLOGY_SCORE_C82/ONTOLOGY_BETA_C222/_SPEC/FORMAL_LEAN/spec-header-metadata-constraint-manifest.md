# Specification Tier and Lens Instance Constraint Manifest

## Meaning

Each Specification has a Tier and can name a Lens.
Axiom, Component Manifest, Solution, and Entry Manifest apply their declared refinements.

## Formal Manifest

```lean
def spec_header_metadata_admitted (family : AtomFamily) (template : Option NodeRef)
    (tier : Option Int) (lens : Option String) : Bool :=
  if family != .spec then tier.isNone && lens.isNone
  else
    let required_tier := if template == some component_manifest_template.ref then some (1 : Int)
      else if template == some solution_template.ref || template == some axiom_template.ref then some 0
      else none
    let lens_is_spec := template == some axiom_template.ref || template == some entry_manifest_template.ref
    tier.isSome && required_tier.all (fun value => tier == some value) &&
      (!lens_is_spec || lens.all (· == "SPEC"))

def spec_header_metadata_constraint :
    InstanceConstraint (AtomFamily × Option NodeRef × Option Int × Option String) where
  name := "Specification Tier and Lens"
  properties := [Atom.Header.family, Atom.Header.Context.template, Atom.Header.tier, Atom.Header.Context.lens]
  holds := fun (family, template, tier, lens) => spec_header_metadata_admitted family template tier lens = true
```

## Formal Validation

```lean
#guard spec_header_metadata_admitted .spec (some axiom_template.ref) (some 0) (some "SPEC")
#guard !spec_header_metadata_admitted .spec (some axiom_template.ref) (some 1) (some "SPEC")
#guard !spec_header_metadata_admitted .spec (some entry_manifest_template.ref) (some 2) (some "DES")
#guard !spec_header_metadata_admitted .ticket none (some 1) none
```
