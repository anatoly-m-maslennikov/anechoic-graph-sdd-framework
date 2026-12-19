---
Atom Family: SPEC
Atom ID: AN-S-5709
Concern:
  Subject: Component Manifest
  Path: Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification//Manifest//Structure
    Manifest
  Relation: IS_NARROWER_THAN
Context:
  Template: model_manifest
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

Component Manifest Template Manifest

## Meaning

A Component Manifest declares a prose Purpose, formal Component Identity, and formal Component Contract.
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

The Component Contract declares Access and may declare several Endpoints and
Schemas directly. The Component Solution may implement those Endpoints.
The Component contains Packages. A Declared Package has its own Manifest.

## Formal Manifest

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_manifest_atom_template_model_manifest
import LAYER_2_ANECHOIC_ABSTRACT_MODEL_C225.model_manifest_node_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MANIFESTS_AND_TEMPLATES_C228.model_manifest_specification_manifest_group_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MANIFESTS_AND_TEMPLATES_C228.model_manifest_template_scope_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_manifest_is_narrower_than
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_manifest_relation_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

def component_manifest_template : AtomTemplate where
  name := "Component Manifest"
  scope := .project
  parent := ⟨structure_manifest_parent.source⟩
  token := "component_manifest"

def component_manifest_template_parent : ModelRelationFact :=
  ⟨component_manifest_template.ref.name, is_narrower_than, component_manifest_template.parent.name⟩

end Anechoic.Model
```
