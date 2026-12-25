---
Atom Family: SPEC
Atom ID: AN-S-5475
Context:
  Template: property_pattern_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5475@1
  - AN-S-5475@2
State:
  Status: archived
  Version: 3
---

## Summary

Atom Relation Property Pattern Manifest

## Meaning

A key in Atom.Header.Relations names a Relation in the catalog.
Its values are references to targets. The catalog supplies the admitted endpoints and Authority.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5431
import Anechoic.Atoms.AN_S_5473
import Anechoic.Atoms.AN_S_5664
import Anechoic.Atoms.AN_S_5686
import Anechoic.Atoms.AN_S_5688
import Anechoic.Atoms.AN_S_5694
import Anechoic.Atoms.AN_S_5695
def atom_relation_source_path : String :=
  "Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom"

def atom_relation_endpoint_type (path : String) : Bool :=
  path == atom.ref.name || path == atom_relation_source_path ||
    path.startsWith (atom_relation_source_path ++ "//")

def atom_relation_pattern : PropertyPattern where
  owner := Atom.Header.relations.ref
  names := (relation_catalog.filter fun relation =>
    relation.endpoints.any fun pair =>
      pair.source.level != .model_entities &&
        (pair.source.allowed_types.isEmpty || pair.source.allowed_types.any atom_relation_endpoint_type)).map (·.name)

def atom_relation_property (relation : Relation) (targets : Cardinality) : PropertyManifest where
  property := ⟨relation.name⟩
  subject := atom_relation_pattern.owner
  value := { format := String, cardinality := targets, authority := some relation.authority }
```
