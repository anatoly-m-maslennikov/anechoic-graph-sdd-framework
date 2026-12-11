---
Atom Family: SPEC
Atom ID: AN-S-5713
Context:
  Template: constraint_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5713@8
  - AN-S-5713@7
  - AN-S-5713@6
  - AN-S-5713@5
  - AN-S-5713@4
  - AN-S-5713@1
  - AN-S-5713@2
  - AN-S-5713@3
State:
  Status: archived
  Version: 9
---

## Summary

Specification Tier and Viewpoint Instance Constraint Manifest

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5442
import Anechoic.Atoms.AN_S_5445
import Anechoic.Atoms.AN_S_5446
import Anechoic.Atoms.AN_S_5458
import Anechoic.Atoms.AN_S_5459
import Anechoic.Atoms.AN_S_5466
import Anechoic.Atoms.AN_S_5485
import Anechoic.Atoms.AN_S_5649
import Anechoic.Atoms.AN_S_5664
import Anechoic.Atoms.AN_S_5708
import Anechoic.Atoms.AN_S_5709
import Anechoic.Atoms.AN_S_5712
import Anechoic.Atoms.AN_S_5714
import Anechoic.Atoms.AN_S_5718
import Anechoic.Atoms.AN_S_5753
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5823
import Anechoic.Atoms.AN_S_5824
def atom_context_viewpoint (family : AtomFamily) : PropertyManifest :=
  if family == .project_config then Atom.Header.Directive.«Project Config».viewpoint
  else Atom.Header.Directive.Specification.viewpoint

def spec_tier_admitted (family : AtomFamily) (template : Option NodeRef) (tier : Option Int) : Bool :=
  if family != .spec then tier.isNone
  else if template_in_branch template component_manifest_template.ref then tier == some 1
  else if template_in_branch template solution_template.ref || template_in_branch template axiom_template.ref then
    tier == some 0
  else tier.isSome

def spec_viewpoint_admitted (family : AtomFamily) (template : Option NodeRef) (viewpoint : Option String) : Bool :=
  if family == .project_config then viewpoint.all ontology_viewpoint_branch.admits
  else if family != .spec then viewpoint.isNone
  else if template_in_branch template ⟨structure_manifest_parent.source⟩ then
    viewpoint.any structure_viewpoint_branch.admits
  else if template_in_branch template axiom_template.ref || template_in_branch template entry_manifest_template.ref then
    viewpoint == some "SPEC"
  else viewpoint.any (fun value => !value.trimAscii.isEmpty)

def spec_header_metadata_admitted (family : AtomFamily) (template : Option NodeRef)
    (tier : Option Int) (viewpoint : Option String) : Bool :=
  spec_tier_admitted family template tier && spec_viewpoint_admitted family template viewpoint

def spec_header_metadata_constraint :
    InstanceConstraint (AtomFamily × Option NodeRef × Option Int × Option String) where
  name := "Specification Tier and Viewpoint"
  properties := [Atom.Header.Identity.role, Atom.Header.Directive.template, Atom.Header.Directive.Specification.tier,
    Atom.Header.Directive.Specification.viewpoint, Atom.Header.Directive.«Project Config».viewpoint]
  holds := fun (family, template, tier, viewpoint) => spec_header_metadata_admitted family template tier viewpoint = true
```

### Meaning

Each Specification requires a Tier and a nonblank Viewpoint. Its Template can restrict the Viewpoint.
Structure Manifests use SWE. Project Config uses ONT when it supplies a Viewpoint.
