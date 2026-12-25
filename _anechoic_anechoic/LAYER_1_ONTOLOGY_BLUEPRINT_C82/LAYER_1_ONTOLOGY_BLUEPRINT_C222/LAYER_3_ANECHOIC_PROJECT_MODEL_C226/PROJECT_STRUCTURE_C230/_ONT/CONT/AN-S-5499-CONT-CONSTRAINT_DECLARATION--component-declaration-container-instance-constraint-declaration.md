---
Atom Family: SPEC
Atom ID: AN-S-5499
Context:
  Template: constraint_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C230
  IS_REPLACEMENT_FOR:
  - AN-S-5499@7
  - AN-S-5499@6
  - AN-S-5499@5
  - AN-S-5499@4
  - AN-S-5499@1
  - AN-S-5499@2
  - AN-S-5499@3
State:
  Status: active
  Version: 8
---

## Summary

Component Declaration Container Instance Constraint Declaration

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.DECLARATIONS_AND_TEMPLATES_C228.property_declaration_atom_header_context_template_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_declaration_atom_relation_property_names
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_declaration_atom_template_model_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.CONSTRAINTS_WORKFLOWS_AND_LIFECYCLE_C235.constraint_declaration_instance_constraint_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.DECLARATIONS_AND_TEMPLATES_C228.model_declaration_axiom_template_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.DECLARATIONS_AND_TEMPLATES_C228.model_declaration_component_declaration_template_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.DECLARATIONS_AND_TEMPLATES_C228.model_declaration_declared_package_template
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_declaration_is_contained_by
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

def component_declaration_container_admitted (template : Option NodeRef) (component_id : Option String) : Bool :=
  component_id.isSome || ![component_declaration_template.ref, declared_package_template.ref,
    axiom_template.ref].any (template_in_branch template)

def component_declaration_container_constraint : InstanceConstraint (Option NodeRef × Option String) where
  name := "Template requires a Component container"
  properties := [Atom.Header.Directive.template, atom_relation_property is_contained_by (exactly 1)]
  holds := fun (template, component_id) => component_declaration_container_admitted template component_id = true

end Anechoic.Model
```

### Meaning

Component and Declared Packages belong directly to a Component.
An Axiom belongs to the Project Component, whose role is resolved by the Project.
These Atoms can also declare a parent Atom through IS_CHILD_OF.
