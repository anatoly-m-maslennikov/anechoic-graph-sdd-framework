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
  - AN-S-5713@10
  - AN-S-5713@9
  - AN-S-5713@8
  - AN-S-5713@7
  - AN-S-5713@6
  - AN-S-5713@5
  - AN-S-5713@4
  - AN-S-5713@1
  - AN-S-5713@2
  - AN-S-5713@3
State:
  Status: active
  Version: 11
---

## Summary

Specification Tier and Viewpoint Instance Constraint Manifest

## Formal Manifest

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.property_manifest_atom_header_context_project_config_viewpoint_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.property_manifest_atom_header_context_specification_tier_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.property_manifest_atom_header_context_specification_viewpoint_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_manifest_atom_family_format
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.property_manifest_atom_header_atom_family_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MANIFESTS_AND_TEMPLATES_C228.property_manifest_atom_header_context_template_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_manifest_atom_template_model_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.CONSTRAINTS_WORKFLOWS_AND_LIFECYCLE_C235.constraint_manifest_instance_constraint_manifest
import LAYER_2_ANECHOIC_ABSTRACT_MODEL_C225.model_manifest_node_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MANIFESTS_AND_TEMPLATES_C228.model_manifest_axiom_template_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MANIFESTS_AND_TEMPLATES_C228.model_manifest_component_manifest_template_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MANIFESTS_AND_TEMPLATES_C228.model_manifest_declared_package_manifest_template
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MANIFESTS_AND_TEMPLATES_C228.model_manifest_schema_manifest_template
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MANIFESTS_AND_TEMPLATES_C228.model_manifest_specification_manifest_group_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MANIFESTS_AND_TEMPLATES_C228.model_manifest_solution_template_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.axis_manifest_viewpoint_axis_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_manifest_relation_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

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
  else if template_in_branch template schema_manifest_template.ref then
    viewpoint.any structure_viewpoint_branch.admits
  else if template_in_branch template declared_package_manifest_template.ref then
    viewpoint == some "SPEC" || viewpoint.any structure_viewpoint_branch.admits
  else if template_in_branch template ⟨structure_manifest_parent.source⟩ then
    viewpoint.any structure_viewpoint_branch.admits
  else if template_in_branch template axiom_template.ref then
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

end Anechoic.Model
```

### Meaning

Each Specification requires a Tier and a nonblank Viewpoint. Its Template can restrict the Viewpoint.
Structure Manifests use SWE. Declared Package Manifests also admit SPEC.
Project Config uses ONT when it supplies a Viewpoint.
