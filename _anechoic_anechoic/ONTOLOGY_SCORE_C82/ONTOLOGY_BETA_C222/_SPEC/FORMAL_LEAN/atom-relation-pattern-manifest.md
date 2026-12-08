## Summary

Atom Relation Property Pattern Manifest

## Meaning

A key in Atom.Header.Relations names a Relation in the catalog.
Its values are references to targets. The catalog supplies the admitted endpoints and Authority.

## Formal Manifest

```lean
def atom_relation_source_path : String :=
  "Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom"

def atom_relation_pattern : PropertyPattern where
  owner := Atom.Header.relations.ref
  names := (relation_catalog.filter fun relation =>
    relation.endpoints.any fun pair =>
      pair.source.level != .model_entities &&
        (pair.source.allowed_types.isEmpty || pair.source.allowed_types.any fun path =>
          path == atom_relation_source_path || path.startsWith (atom_relation_source_path ++ "//"))).map (·.name)
```
