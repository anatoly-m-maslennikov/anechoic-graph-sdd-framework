---
Atom Family: SPEC
Atom ID: AN-S-5712
Context:
  Template: model_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C228
  IS_REPLACEMENT_FOR:
  - AN-S-5712@5
State:
  Status: archived
  Version: 6
---

## Summary

Endpoint Manifest Template Manifest

## Meaning

An Endpoint Manifest declares a Purpose, formal Identity, formal Contract, and Solution.
The Solution is one Lean block. It declares imports before the supporting Endpoints and the implementation.
Import Manifest specializes Endpoint Manifest for imported bindings.

The Template uses the existing `entry_manifest` carrier token.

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

def entry_manifest_template : AtomTemplate where
  name := "Endpoint Manifest"
  scope := .project
  parent := ⟨spec_manifest_parent.source⟩
  token := "entry_manifest"
  allows_omission := true

def entry_manifest_template_parent : ModelRelationFact :=
  ⟨entry_manifest_template.ref.name, is_narrower_than, entry_manifest_template.parent.name⟩

end Anechoic.Model
```
