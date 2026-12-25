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
  - AN-S-5475@1
  - AN-S-5475@2
  - AN-S-5475@3
State:
  Status: archived
  Version: 4
---

## Summary

Atom Relation Property Names

## Meaning

A key in Atom.Header.Relations names a Relation in the catalog.
Its values are references to targets. The catalog supplies the admitted endpoints and Authority.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5431
import Anechoic.Atoms.AN_S_5473
import Anechoic.Atoms.AN_S_5695
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5823
import Anechoic.Atoms.AN_S_5824
def atom_relation_source_path : String :=
  "Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom"

def atom_relation_endpoint_type (path : String) : Bool :=
  path == atom.ref.name || path == atom_relation_source_path ||
    path.startsWith (atom_relation_source_path ++ "//")

def atom_relation_names : List String :=
  (relation_catalog.filter fun relation =>
    relation.endpoints.any fun pair =>
      pair.source.level != .model_entities &&
        (pair.source.allowed_types.isEmpty || pair.source.allowed_types.any atom_relation_endpoint_type)).map (·.name)

def atom_relation_property (relation : Relation) (targets : Cardinality) : PropertyManifest where
  property := ⟨relation.name⟩
  subject := .owned (.property Atom.Header.relations.ref)
  value := { format := String, cardinality := targets, authority := some relation.authority }
```
