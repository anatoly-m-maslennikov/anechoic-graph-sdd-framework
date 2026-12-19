---
Atom Family: SPEC
Atom ID: AN-S-5684
Context:
  Template: model_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C235
  IS_REPLACEMENT_FOR:
  - AN-S-5684@5
  - AN-S-5684@4
  - AN-S-5684@1
  - AN-S-5684@2
  - AN-S-5684@3
State:
  Status: active
  Version: 6
---

## Summary

Workflow Template Declaration

## Meaning

A Workflow names Project configuration for an ordered workflow.
The Anechoic Model supplies this Template to Project Config.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_declaration_atom_family_format
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_declaration_atom_template_model_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_declaration_project_config_atom_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.DECLARATIONS_AND_TEMPLATES_C228.model_declaration_template_scope_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_declaration_is_narrower_than
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_declaration_relation_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

def workflow_template : AtomTemplate where
  name := "Workflow"
  scope := .project_config
  parent := project_config_atom_family.node_ref
  token := "workflow"

def workflow_template_parent : ModelRelationFact :=
  ⟨workflow_template.ref.name, is_narrower_than, workflow_template.parent.name⟩

end Anechoic.Model
```
