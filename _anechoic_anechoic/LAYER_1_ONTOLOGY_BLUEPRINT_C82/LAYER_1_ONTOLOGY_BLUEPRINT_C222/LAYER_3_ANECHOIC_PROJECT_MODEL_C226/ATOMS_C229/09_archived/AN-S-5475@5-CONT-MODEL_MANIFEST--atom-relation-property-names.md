---
Atom Family: SPEC
Atom ID: AN-S-5475
Context:
  Template: model_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5475@4
  - AN-S-5475@1
  - AN-S-5475@2
  - AN-S-5475@3
State:
  Status: archived
  Version: 5
---

## Summary

Atom Relation Property Names

## Meaning

A key in Atom.Header.Relations names a Relation in the catalog.
Its values are references to targets. The catalog supplies the admitted endpoints and Authority.

## Formal Manifest

```lean
import LAYER_1_LEAN_EDSL_C224.model_manifest_anechoic_lean_edsl_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.node_manifest_atom_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.property_manifest_header_relations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_manifest_relation_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

def atom_relation_source_path : String :=
  "Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom"

def atom_relation_endpoint_type (path : String) : Bool :=
  path == atom.ref.name || path == atom_relation_source_path ||
    path.startsWith (atom_relation_source_path ++ "//")

def atom_relation_names_from (relations : List Relation) : List String :=
  (relations.filter fun relation =>
    relation.endpoints.any fun pair =>
      pair.source.level != .model_entities &&
        (pair.source.allowed_types.isEmpty || pair.source.allowed_types.any atom_relation_endpoint_type)).map (·.name)

end Anechoic.Model

namespace Anechoic.Model
open Anechoic.RelationModel

def atom_relation_property (relation : Relation) (targets : Cardinality) : PropertyManifest where
  property := ⟨relation.name⟩
  subject := .owned (.property Atom.Header.relations.ref)
  value := { format := String, cardinality := targets, authority := some relation.authority }

end Anechoic.Model
```
