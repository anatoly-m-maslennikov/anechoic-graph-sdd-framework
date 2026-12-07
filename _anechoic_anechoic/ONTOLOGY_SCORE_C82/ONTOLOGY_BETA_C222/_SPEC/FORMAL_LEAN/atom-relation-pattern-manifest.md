# Atom Relation Property Pattern Manifest

## Meaning

A direct Property of Atom.Header.Relations takes its name from the Relation catalog.
Its Relation must admit an Atom instance as source.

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

```lean
private def ticket_relation_reference (relation : Relation) : PropertyManifest where
  property := ⟨relation.name⟩
  subject := .owned (.property Atom.Header.relations.ref)
  cardinality := ⟨0, some 1⟩
  value := { format := String, cardinality := ⟨1, none⟩, authority := some relation.authority }
```

## Formal Validation

```lean
#guard (atom_relation_pattern.names.contains is_blocked_by.name &&
  atom_relation_pattern.names.contains blocks.source.name &&
  !atom_relation_pattern.names.contains imports.name &&
  !atom_relation_pattern.names.contains "UNKNOWN_RELATION")

#guard (decide atom_relation_pattern.names.Nodup)
```
