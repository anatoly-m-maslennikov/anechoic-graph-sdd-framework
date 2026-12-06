# Header.Relations.BLOCKS

## Meaning

Derive BLOCKS from the inverse of IS_BLOCKED_BY.
Materialize the stable Task Atom IDs in the DB.

## Formal Manifest

```lean
def blocks_property : PropertyManifest where
  property := ⟨blocks.source.name⟩
  subject := .owned (.property atom_relations.ref)
  cardinality := ⟨0, some 1⟩
  value := {
    value_type := String
    authority := some .derived
    cardinality := ⟨1, none⟩
    accepts := fun target => is_task_atom_id target = true
  }
```
