---
Atom Family: SPEC
Atom ID: AN-S-5713
Context:
  Template: constraint_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5713@11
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
  Version: 12
---

## Summary

Specification Tier and Viewpoint Instance Constraint Declaration

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.property_declaration_atom_header_context_project_config_viewpoint_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.property_declaration_atom_header_context_specification_tier_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.property_declaration_atom_header_context_specification_viewpoint_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_declaration_atom_family_format
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.property_declaration_atom_header_atom_family_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.DECLARATIONS_AND_TEMPLATES_C228.property_declaration_atom_header_context_template_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_declaration_atom_template_model_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.CONSTRAINTS_WORKFLOWS_AND_LIFECYCLE_C235.constraint_declaration_instance_constraint_declaration
import LAYER_2_ANECHOIC_ABSTRACT_MODEL_C225.model_declaration_node_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.DECLARATIONS_AND_TEMPLATES_C228.model_declaration_axiom_template_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.DECLARATIONS_AND_TEMPLATES_C228.model_declaration_component_declaration_template_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.DECLARATIONS_AND_TEMPLATES_C228.model_declaration_project_declaration_template
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.DECLARATIONS_AND_TEMPLATES_C228.model_declaration_declared_package_template
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.DECLARATIONS_AND_TEMPLATES_C228.model_declaration_declared_schema_template
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.DECLARATIONS_AND_TEMPLATES_C228.model_declaration_specification_declaration_group_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.DECLARATIONS_AND_TEMPLATES_C228.model_declaration_solution_template_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.axis_declaration_viewpoint_axis_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_declaration_relation_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

def atom_context_viewpoint (family : AtomFamily) : PropertyDeclaration :=
  if family == .project_config then Atom.Header.Directive.«Project Config».viewpoint
  else Atom.Header.Directive.Specification.viewpoint

def spec_tier_admitted (family : AtomFamily) (template : Option NodeRef) (tier : Option Int) : Bool :=
  if family != .spec then tier.isNone
  else if template == some project_declaration_template.ref then tier == some (-1) || tier == some 1
  else if template_in_branch template component_declaration_template.ref then tier == some 1
  else if template_in_branch template solution_template.ref || template_in_branch template axiom_template.ref then
    tier == some 0
  else tier.isSome

def spec_viewpoint_admitted (family : AtomFamily) (template : Option NodeRef) (viewpoint : Option String) : Bool :=
  if family == .project_config then viewpoint.all ontology_viewpoint_branch.admits
  else if family != .spec then viewpoint.isNone
  else if template_in_branch template declared_schema_template.ref then
    viewpoint.any structure_viewpoint_branch.admits
  else if template_in_branch template declared_package_template.ref then
    viewpoint == some "SPEC" || viewpoint.any structure_viewpoint_branch.admits
  else if template_in_branch template ⟨structure_declaration_parent.source⟩ then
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
A Project Declaration may use tier −1 for the root carrier or tier 1 for
historical Project carriers. Other Component Declarations require tier 1.
This rule validates metadata only; it does not select or authorize a root.
Structure Declarations use SWE. Declared Packages also admit SPEC.
Project Config uses ONT when it supplies a Viewpoint.
