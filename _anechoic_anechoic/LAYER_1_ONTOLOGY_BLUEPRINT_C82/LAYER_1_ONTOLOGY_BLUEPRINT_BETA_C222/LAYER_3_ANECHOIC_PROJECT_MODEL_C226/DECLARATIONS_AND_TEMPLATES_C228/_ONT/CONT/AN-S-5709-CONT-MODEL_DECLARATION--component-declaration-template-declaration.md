---
Atom Family: SPEC
Atom ID: AN-S-5709
Concern:
  Subject: Component Declaration
  Path: Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification//Declaration//Structure
    Declaration
  Relation: IS_NARROWER_THAN
Context:
  Template: model_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C228
  IS_REPLACEMENT_FOR:
  - AN-S-5709@8
  - AN-S-5709@7
  - AN-S-5709@6
  - AN-S-5709@5
State:
  Status: active
  Version: 9
---

## Summary

Component Declaration Template Declaration

## Meaning

A Component Declaration declares a prose Purpose, formal Component Identity, and formal Component Contract.
The Component Identity declares the Component ID and the direct parent
Component ID in the `parent` field. The Project root declares no parent.
Resolve parent IDs against the admitted Component identities. Check any
parent also declared in the carrier header against the formal Identity.

The formal Component Identity shall declare its Model-defined Parameters.

- Declare `order` with the Boolean field `ordered`. If `ordered` is true,
  include an integer `number` for the position among siblings. If
  `ordered` is false, omit `number`.
- Declare Execution as `In-Process` or `Process`. Declare Runtime Role
  when the Component has a Model-defined role.
- Declare the implementation languages of each implemented Component.
  For Programmatic Beta these include Lean, Python, TypeScript, and Rust.
  A Component with no implementation may omit Language.

The Component Contract declares Access and may declare several Endpoints.
The Component Solution may implement those Endpoints. The Component also
contains Packages. Each Schema belongs to its own Declared Package.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_declaration_atom_template_model_declaration
import LAYER_2_ANECHOIC_ABSTRACT_MODEL_C225.model_declaration_node_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.DECLARATIONS_AND_TEMPLATES_C228.model_declaration_specification_declaration_group_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.DECLARATIONS_AND_TEMPLATES_C228.model_declaration_template_scope_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_declaration_is_narrower_than
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_declaration_relation_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

def component_declaration_template : AtomTemplate where
  name := "Component Declaration"
  scope := .project
  parent := ⟨structure_declaration_parent.source⟩
  token := "component_declaration"
  sections := ["Purpose", "Formal Identity", "Formal Access", "Formal Contract"]

def component_declaration_template_parent : ModelRelationFact :=
  ⟨component_declaration_template.ref.name, is_narrower_than, component_declaration_template.parent.name⟩

end Anechoic.Model
```
